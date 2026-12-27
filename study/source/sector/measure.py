"""Audit actual saved flow, static pressure and mean velocity at each open face."""
from pathlib import Path
import re,sys,json
import numpy as np
from deck import make

def vec(txt):
    return np.fromstring(txt.replace('(',' ').replace(')',' '),sep=' ')
def patch(txt,n,N,internal=None):
    s=re.search(r'\b'+n+r'\s*\{([^}]+)\}',txt)[1]
    if 'zeroGradient' in s:return internal
    value=re.search(r'\bvalue\s+(.*?);',s,re.S)[1]
    if value.startswith('nonuniform'):
        a=vec(value[value.index('('):]).reshape(N,-1)
    else:
        a=np.tile(vec(value.split('uniform')[1]),(N,1))
    assert np.isfinite(a).all()
    return a.reshape(N) if a.shape[1]==1 else a
def audit(c):
    read=lambda f:(c/f).read_text()
    d=json.loads(read('transfer.json')); rho=d['rho']; poly='constant/polyMesh/'
    mesh=read('log.checkMesh')
    assert 'Mesh OK.' in mesh and 'Number of regions: 1 (OK)' in mesh and 'conflicting points' not in mesh
    cells=int(re.search(r'cells:\s+(\d+)',mesh)[1])
    owner=np.fromstring(read(poly+'owner').split('(\n',1)[1].split(')')[0],sep=' ',dtype=int)
    patches=re.findall(r'(\w+) \{ type patch; nFaces (\d+); startFace (\d+);',read(poly+'boundary'))
    assert len(patches)==27
    m=round((int(patches[3][1])/2)**.5)
    assert all(int(h[1])==2*m*m for h in patches[3:])
    scale=float(read('scale')) if (c/'scale').exists() else 1
    idx,vol,select,centers=make(c,d,m,0,probes=True,scale=scale)
    assert len(select)==cells
    if centers is not None:
        other=np.fromstring(read(poly+'neighbour').split('(\n',1)[1].split(')')[0],sep=' ',dtype=int)
        o=owner[:len(other)]
        above=centers[:,2]>.434
        section=np.flatnonzero((~above[o])&above[other])
        left=centers[o[section],1]<0
        assert left.any() and (~left).any()
        points=vec(read(poly+'points').split('(\n',1)[1]).reshape(-1,3)
        W=int(re.search(r'walls .*?startFace (\d+)',read(poly+'boundary'))[1])
        ids=vec(read(poly+'faces').split('(\n',1)[1].replace('4(','(')).astype(int).reshape(-1,4)[W:]
        A,B,C,D=points[ids].transpose(1,0,2)
        normal=np.cross(C-A,D-B)
        dy=abs(((centers[owner[W:]]-(A+B+C+D)/4)*normal).sum(axis=1))/np.linalg.norm(normal,axis=1)
    log=read('log.simpleFoam')
    assert 'Selecting RAS turbulence model kOmegaSST' in log
    report=[]
    for t in sorted(int(f.name) for f in c.iterdir() if f.name.isdigit() and int(f.name)>0):
        step=log.split('\nTime = '+str(t)+'\n')[1].split('\nTime =')[0]
        if 'ExecutionTime =' not in step:continue
        res={k:float(v) for k,v in re.findall(r'Solving for (\w+), Initial residual = ([^,]+),',step)}
        assert len(res)==6
        p0,p=read(str(t)+'/p').split('boundaryField')
        P=vec(p0.split('List<scalar>')[1].split('(',1)[1].split(')')[0]);assert len(P)==cells
        phi,U=[read(str(t)+'/'+f).split('boundaryField')[1] for f in ('phi','U')]
        values={}; flows=[]; stat=[]; total=[]
        for n,N,S in patches:
            N,S=int(N),int(S)
            q=patch(phi,n,N)*rho
            pb=patch(p,n,N,P[owner[S:S+N]])*rho/1e5
            H=pb+.5*np.sum(patch(U,n,N)**2,axis=1)*rho/1e5
            values[n]=dict(kgOut=q.sum(),staticBar=q@pb/q.sum(),totalBar=q@H/q.sum(),
                           positive=int((q>0).sum()),negative=int((q<0).sum()))
            flows.append(q.sum());stat.append(q@pb);total.append(q@H)
        out=sum(flows[3:]); loss=-sum(total)/out
        rec=dict(step=t,cells=cells,CPU=float(re.search('ExecutionTime = (\\S+)',step)[1]),
                 residuals=res,maxRes=max(res.values()),out=out,balance=abs(sum(flows))/out,
                 cutIn=[-x for x in flows[1:3]],staticBar=-sum(stat)/out,lossBar=loss,
                 deltaPercent=100*(loss/d['lossBar']-1),
                 feedToLeftStatic=values['feed']['staticBar']-values['left']['staticBar'],
                 maxMouthErr=max(abs(q/v['kgOut']-1) for q,v in zip(flows[3:],d['mouths'])),ports=values)
        ps=np.bincount(idx,weights=P[select]*vol)/np.bincount(idx,weights=vol)*rho/1e5
        rec['ringStaticBar']=list(ps)
        rec['feedStaticBar']=values['feed']['staticBar']-ps[18]
        rec['feedTotalToStaticBar']=values['feed']['totalBar']-ps[18]
        rec['feedAdjacentBar']=[values['feed']['staticBar']-ps[j] for j in [17,19]]
        rec['networkFeedBar']=d['stubBar']+d['twigBar'][1]
        rec['feedDeltaPercent']=100*(rec['feedStaticBar']/rec['networkFeedBar']-1)
        if centers is not None:
            flux=vec(read(str(t)+'/phi').split('List<scalar>')[1].split('(',1)[1].split(')')[0])
            assert len(flux)==len(other)
            rec['branchKg']=[rho*flux[section[f]].sum() for f in (left,~left)]
            kval=vec(read(str(t)+'/k').split('List<scalar>')[1].split('(',1)[1].split(')')[0])
            yp=.09**.25*np.sqrt(kval[owner[W:]])*dy/2.7112939274941096e-7
            rec['yProxy_min_median_max']=list(np.quantile(yp,[0,.5,1]))
        if report:rec['drift']=loss/report[-1]['lossBar']-1
        report.append(rec)
        print(c,t,*[f'{rec[x]:.7g}' for x in ['CPU','maxRes','balance','staticBar','lossBar','feedStaticBar','feedDeltaPercent','maxMouthErr']],rec['cutIn'])
    (c/'audit.json').write_text(json.dumps(dict(ended=log.rstrip().endswith('End'),history=report),indent=2,allow_nan=False))
if __name__=='__main__':
    for c in sys.argv[1:]:audit(Path(c))
