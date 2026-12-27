"""Budget-limited geometric sensitivity experiment. See search.md for limits."""
from thermal import digest,solve,stations,ROOT,write_result,gci
from math import pi
import numpy as np
import itertools,json,csv,subprocess
from scipy.optimize import brentq
from pathlib import Path

g=json.loads(Path(__file__).with_name('geometry.json').read_text())
sha=digest(g)
feed=float(subprocess.check_output(['node','-e',"console.log(require('./network.js')(require('./geometry.json'),-1,86,.6).nominalLoss-86)"],cwd=Path(__file__).resolve().parent))
budget=110-feed
skins=[.5,.78125,1.5625,3.125,6.25,12.5,25,50]
def inputs(factor):
    global ref,r,z,bulk,q,rho,mu,pr,kg,ds,refine
    refine=factor
    ref=solve(g,1,.5,refine=factor)
    r,z,bulk,q,rho,mu,pr,kg=[],[],[],[],[],[],[],[]
    for row in ref['sections']:
        r.append(row['r']*.001);z.append(row['z']*.001);bulk.append(row['bulk']);q.append(row['q'])
        rho.append(row['rho']);pr.append(row['Pr'])
        w=g['width']*.001; d=row['depth']*.001;D=2*w*d/(w+d)
        mu.append(g['mass']/(row['count']*w*d)*D/row['Re'])
        kg.append(row['h']*D/row['Nu'])
    r,z,bulk,q,rho,mu,pr,kg=map(np.array,[r,z,bulk,q,rho,mu,pr,kg])
    ds=np.hypot(np.diff(z),np.diff(r))
    
inputs(1)

def screen(options,ks):
    """Rank by an insulated-tip one-dimensional fin, retaining the full pressure law."""
    w=np.array([a['width']*.001 for a in options])[:,None]
    geom=np.array([stations(a,refine) for a in options])
    d=geom[:,:,2]; N=geom[:,:,3]
    pitch=2*pi*r/N; b=pitch-w
    G=g['mass']/(N*w*d); D=2*w*d/(w+d)
    Re=G*D/mu
    def f(eps):
        x=-1.8*np.log10((eps/3.7)**1.11+6.9/Re)
        for _ in range(9): x=-2*np.log10(eps/3.7+2.51*x/Re)
        return x**-2
    fs=f(0);fr=f(ks*1e-6/D)
    nu=fs/8*(Re-1000)*pr/(1+12.7*np.sqrt(fs/8)*(pr**(2/3)-1))*(fr/fs)**ref['exponent']
    h=nu*kg/D
    dp=fr*G*G/(2*rho*D)
    loss=.5*np.sum((dp[:,:-1]+dp[:,1:])*ds+(G[:,:-1]**2+G[:,1:]**2)*np.diff(1/rho),axis=1)*1e-5
    m=np.sqrt(2*h/(320*b))
    fin=g['wall']*.001/320+pitch/(h*(w+2*np.tanh(m*d)/m))
    return loss,np.max(bulk+fin*q,axis=1)

def choices():
    # A finite family, no claim of global minimisation.
    for w in [.914,1.016,1.321,2.032,2.54,2.95]:
        for N in range(24,145,8):
            count=[4*N,2*N,N,N,N,2*N,2*N]
            if min(2000*pi*R/C-w for _,R,_,C in stations(dict(g,count=count)))<.4: continue
            seen=set()
            for a,f,s in itertools.product([1.321,2.032,2.54,2.95,4.19,4.98],[2.54,2.95,4.19,4.98],(0,1)):
                if a>f:continue
                depths=[f,f,f if s else a,a,f if s else a,f,f]
                if tuple(depths) in seen: continue
                seen.add(tuple(depths))
                yield dict(g,width=w,count=count,depth=depths)

def exact(a):
    return a['width'] in (2.54,2.95) and all(x==a['width'] for x in a['depth'])

def matched(loss,ks):
    def expanded(t):
        return dict(g,depth=[x*t for x in g['depth']])
    scale=brentq(lambda t:screen([expanded(t)],ks)[0][0]-loss,.5,6)
    return expanded(scale)

def score(a,ks):
    ans=solve(a,1,ks)
    return ans['peak'],ans['loss']+feed

def band(a,ks):
    vals=[solve(a,1,ks,exponent=p)['peak'] for p in [.266,.487]]
    return min(vals),max(vals)

def row(a,ks,label,ntry,exact_count):
    pk,loss=score(a,ks)
    base=matched(loss-feed,ks)
    bpk,bloss=score(base,ks)
    low,high=band(a,ks)
    return dict(source_geometry=sha,geometry=digest(a),baseline_geometry=digest(base),skin_um=ks,group=label,screened=ntry,
                precise=exact_count,peak_K=pk,loss_bar=loss,low_K=low,high_K=high,matched_K=bpk,matched_bar=bloss,
                cooler_K=bpk-pk,width_mm=a['width'],depth_mm=a['depth'][3],outer_depth_mm=a['depth'][0],
                shoulder_depth_mm=a['depth'][2],throat_count=a['count'][3],rib_mm=2*pi*a['r'][3]/a['count'][3]-a['width'],
                matched_depth_mm=base['depth'][3])

def main():
    options=list(choices())
    strict=np.array([exact(a) for a in options])
    print('feed',feed,'options',len(options),'squares',sum(strict),flush=True)
    rows=[]
    for ks in reversed(skins):
        loss,est=screen(options,ks)
        for label,mask in [('square',strict),('recombined',~strict)]:
            ids=np.flatnonzero(mask & (loss<=budget))
            if not len(ids): continue
            top=sorted(ids,key=est.__getitem__)[:20]
            winner=min(top,key=lambda i:score(options[i],ks)[0])
            a=options[winner]
            info=row(a,ks,label,len(ids),len(top))
            print(info,flush=True)
            rows.append(info)
            if ks==50 and label=='recombined':
                base=matched(info['loss_bar']-feed,ks)
                result=dict(geometry=digest(a),source_geometry=sha,search_space=len(options),feed_bar=feed,
                    candidate=a,matched_candidate=base,detail=info,sections=solve(a,1,ks)['sections'])
                write_result('redrawn.json',result)
    with open(ROOT/'redraw.csv','w') as fp:
        out=csv.DictWriter(fp,fieldnames=list(rows[0]))
        out.writeheader();out.writerows(rows)
def fine():
    candidate=json.loads((ROOT/'redrawn.json').read_text())
    a=candidate['candidate']
    assert candidate['geometry']==digest(a) and candidate['source_geometry']==sha
    inputs(16)
    loss=screen([a],50)[0][0]
    base=matched(loss,50)
    checks=[]
    for factor in [4,8,16]:
        vals=[solve(x,1,50,n=2*factor,refine=factor) for x in (a,base)]
        checks.append([dict(geometry=digest(x),n=ans['n'],sections=len(ans['sections']),peak_K=ans['peak'],
                peak_z_mm=ans['location'],loss_bar=ans['loss']+feed,energy=ans['energy']) for x,ans in zip((a,base),vals)])
        print(checks[-1],flush=True)
    alt=[]
    for exp in (.266,.487):
        pair=[solve(x,1,50,n=12,refine=16,exponent=exp)['peak'] for x in (a,base)]
        alt.append(dict(exponent=exp,peak_K=pair[0],matched_K=pair[1],cooler_K=pair[1]-pair[0]))
    ans=dict(geometry=digest(a),source_geometry=sha,matched=base,baseline_geometry=digest(base),checks=checks,
             cooler_K=checks[-1][1]['peak_K']-checks[-1][0]['peak_K'],bands_n12=alt,
             gci=gci([run[0]['peak_K'] for run in checks]),
             paired=gci([run[1]['peak_K']-run[0]['peak_K'] for run in checks]))
    write_result('redraw-checks.json',ans)
    print(ans['cooler_K'],alt,flush=True)
if __name__=='__main__':
    import sys
    if 'fine' not in sys.argv: main()
    fine()
