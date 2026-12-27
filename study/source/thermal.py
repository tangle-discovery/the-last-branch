"""Reduced heat model. Inputs in geometry.json units. Internal SI units."""
from pathlib import Path
from functools import lru_cache
import json, math, hashlib
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from math import pi, log10, log, sqrt, hypot

def digest(g):
    raw=Path(__file__).with_name("geometry.json").read_bytes()
    if g!=json.loads(raw):
        raw=json.dumps(g,sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()

def darcy(Re,eps=0.0):
    if Re<3000: raise ValueError('outside turbulent range')
    x=-1.8*log10((eps/3.7)**1.11+6.9/Re)
    for _ in range(9): x=-2*log10(eps/3.7+2.51*x/Re)
    return x**-2

@lru_cache(maxsize=128)
def grid(pitch,w,d,t,n,k):
    """Cell-centred half groove. x from channel centre to rib centre.
    y from hot face toward adiabatic rib end. Solid cells only."""
    assert 0<w<pitch and min(t,d,n,k)>0
    dx=np.repeat([w/(2*n),(pitch-w)/(2*n)],n)
    dy=np.r_[np.full(n,t/n),np.full(3*n,d/(3*n))]
    x,y=np.meshgrid(np.cumsum(dx)-dx/2,np.cumsum(dy)-dy/2)
    mask=(y<t)|(x>w/2)
    ids=np.full(mask.shape,-1,int)
    ids[mask]=np.arange(mask.sum())
    row=[];col=[];vals=[]
    for L,D,S,F in ((ids,dx,dy,mask),(ids.T,dy,dx,mask.T)):
        connected=F[:,1:]&F[:,:-1]
        a=L[:,:-1][connected]; b=L[:,1:][connected]
        conduct=(2*k*S[:,None]/(D[1:]+D[:-1]))[connected]
        row.extend([a,a,b,b]); col.extend([a,b,a,b]);vals.extend([conduct,-conduct,-conduct,conduct])
    A=coo_matrix((np.hstack(vals),(np.hstack(row),np.hstack(col))),shape=(mask.sum(),)*2).tocsr()
    wet=np.r_[ids[n-1,:n],ids[n:,n]]
    area=np.r_[dx[:n],dy[n:]]
    resist=np.repeat([dy[n-1]/(2*k),dx[n]/(2*k)],[n,3*n])
    return A,wet,area,resist,dx,dy,x[mask],y[mask],(dy[:,None]*dx)[mask]

def section(pitch,w,d,t,h,q,n=8,k=320,mms=False):
    A,wet,area,resist,dx,dy,x,y,V=grid(pitch,w,d,t,n,k)
    film=area/(1/h+resist)
    rhs=np.zeros_like(x)
    rhs[:len(dx)]=dx*q
    if mms:
        # Exact T=cos(ax)cos(by), with prescribed Robin data on the wet perimeter.
        a=2*pi/pitch; b=pi/(t+d)
        T=lambda x,y:np.cos(a*x)*np.cos(b*y)
        rhs=k*(a*a+b*b)*T(x,y)*V
        xf=x[wet[:n]]; yr=y[wet[n:]]
        amb=np.r_[T(xf,t)-k/h*b*np.cos(a*xf)*np.sin(b*t),
                  T(w/2,yr)+k/h*a*np.sin(a*w/2)*np.cos(b*yr)]
        rhs[wet]+=film*amb
    mat=A+diags(np.bincount(wet,weights=film,minlength=A.shape[0]),format="csr")
    u=spsolve(mat,rhs)
    if mms: return float(np.sqrt(np.sum(V*(u-T(x,y))**2)/V.sum()))
    return float(u[:len(dx)].max()+q*dy[0]/(2*k)),float(abs(np.dot(film,u[wet])/(q*pitch/2)-1))

def gci(v):
    a,b,c=v
    order=math.log2((a-b)/(b-c)) if (a-b)*(b-c)>0 else None
    if order is None or order<.5:
        return dict(values=v,order=order,converged=False,errorK=3*(max(v)-min(v)))
    return dict(values=v,order=order,converged=True,errorK=1.25*abs(b-c)/(2**min(2,order)-1))

def verify(g):
    j=g['z'].index(0)
    sizes=[2*pi*g['r'][j]/g['count'][j]*.001,g['width']*.001,g['depth'][j]*.001,g['wall']*.001]
    args=sizes+[200000,g['heat']*1e6]
    levels=[8,16,32]
    mms=[section(*args,n=n,mms=True) for n in levels]
    order=[math.log2(x/y) for x,y in zip(mms,mms[1:])]
    ref=[(R,darcy(R),(.79*log(R)-1.64)**-2) for R in (1e4,3e4,1e5,3e5,1e6,3e6)]
    miss=max(abs(x/y-1) for R,x,y in ref)
    rise,err=zip(*(section(*args,n=n) for n in levels))
    index=gci(rise)
    assert max(abs(p-2) for p in order)<.1 and miss<.02 and max(err)<.001
    return dict(geometry=digest(g),grids=levels,MMS_L2=mms,orders=order,smooth=ref,max_miss=miss,
                illustrative_h_W_m2K=args[-2],wall_minus_bulk=index,energy=err)


def stations(g,refine=1):
    """20 points. Retain stations on both sides of each count transition."""
    out=[]
    splits=[6,4,2,1,2,1]
    for i,base in enumerate(splits):
        for j in range(base*refine+1):
            f=j/(base*refine)
            value=lambda key:g[key][i]*(1-f)+g[key][i+1]*f
            options=[i+int(f>=.5)]
            if f==.5 and g['count'][i]!=g['count'][i+1]: options=[i,i+1]
            for k in options:
                pt=(value('z'),.001*value('r'),.001*value('depth'),g['count'][k])
                if not out or pt!=out[-1]: out.append(pt)
    return out

@lru_cache(maxsize=4)
def fluid(p,T):
    import CoolProp.CoolProp as cp
    state=cp.AbstractState("HEOS","Methane")
    state.update(cp.PT_INPUTS,p,T)
    return cp,state,state.hmass()

def solve(g,share,ks,depth=1,heat=1,exponent=.4092585190571006,n=8,refine=1,
          closure='fit',k=320):
    mass=g['mass']*share
    w,t=g['width']*.001,g['wall']*.001
    rstar=g['r'][g['z'].index(0)]*.001
    p0=(g['supply']+g['back'])*5e4
    cp,state,H0=fluid(p0,g['inlet'])
    H=H0
    Qtotal=loss=0.
    rows=[]
    for z,r,d,N in stations(g,refine):
        pitch=2*pi*r/N
        d*=depth
        D=2*w*d/(w+d)
        G=mass/(N*w*d)
        q=g['heat']*1.e6*heat*(rstar/r)**1.8
        qp=q*2*pi*r
        if rows:
            ds=hypot((z-prev_z)*.001,r-prev_r)
            dQ=.5*(prev_qp+qp)*ds
            H+=dQ/mass
            Qtotal+=dQ
        state.update(cp.HmassP_INPUTS,H,p0)
        rho=state.rhomass()
        Re=G*D/state.viscosity()
        Pr=state.Prandtl()
        smooth=darcy(Re)
        f=darcy(Re,ks*1.e-6/D)
        Nu=smooth/8*(Re-1000)*Pr/(1+12.7*sqrt(smooth/8)*(Pr**(2/3)-1))
        if closure=='fit': Nu*=(f/smooth)**exponent
        elif closure=='handbook': Nu*=(f/smooth)**(.68*Pr**.215)
        else: raise ValueError(closure)
        h=Nu*state.conductivity()/D
        rise,err=section(pitch,w,d,t,h,q,n=n,k=k)
        dp=f*G*G/(2*rho*D)
        if rows:
            loss+=.5*(dp+prev_dp)*ds+.5*(G*G+prev_G**2)*(1/rho-1/prev_rho)
        prev_dp,prev_z,prev_r,prev_qp,prev_G,prev_rho=dp,z,r,qp,G,rho
        rows.append(dict(z=z,r=r*1000,depth=d*1000,count=N,bulk=state.T(),wall=state.T()+rise,
                         p=g['supply']-loss/1e5,h=h,Re=Re,Pr=Pr,Nu=Nu,f=f,rho=rho,energy=err,
                         plus=ks*1e-6*G*sqrt(f/8)/state.viscosity(),q=q))
    peak=max(rows,key=lambda r:r['wall'])
    return dict(geometry=digest(g),share=share,ks=ks,depth=depth,heat=heat,exponent=exponent,
                closure=closure,n=n,refine=refine,peak=peak['wall'],location=peak['z'],loss=loss/1e5,
                sections=rows,energy=max(abs((state.hmass()-H0)*mass/Qtotal-1),max(r['energy'] for r in rows)),
                bulk_extrapolation=any(r['bulk']>625 for r in rows))

ROOT=Path(__file__).resolve().parent.parent
def write_result(name,obj):
    temp=ROOT/(name+'.tmp')
    temp.write_text(json.dumps(obj,separators=(',',':'),allow_nan=False)+'\n')
    temp.replace(ROOT/name)

def live_table(g):
    skins=[.5,.78125,1.5625,3.125,6.25,12.5,25,50]
    shares=[x/40 for x in range(16,43)]
    rows=[]
    for ks in skins:
        series=[]
        for flow in shares:
            a=solve(g,flow,ks)
            vals=[a['peak'],solve(g,flow,ks,exponent=.266)['peak'],solve(g,flow,ks,exponent=.487)['peak']]
            cut=[{key:round(r[key],5) for key in ('z','bulk','wall','p','h','q','count','r','depth')} for r in a['sections']]
            series.append(dict(peak=a['peak'],loss=a['loss'],low=min(vals),high=max(vals),sections=cut,
                               extrapolated=a['bulk_extrapolation'] or flow<.5))
        rows.append(series)
        print('tabulated',ks,flush=True)
    write_result('table.json',dict(geometry=digest(g),skins=skins,shares=shares,rows=rows))

def design(g):
    """Locked before training: 12 corners + 36 Latin, 8 Latin + 4 unseen corners."""
    from itertools import product
    corners=list(product(*[(0.,1.)]*4))
    held=(0,5,10,15)
    rng=np.random.default_rng(672105)
    latin=lambda n:np.column_stack([(rng.permutation(n)+rng.random(n))/n for i in range(4)]).tolist()
    xs=[r for j,r in enumerate(corners) if j not in held]+latin(36)+latin(8)+[corners[j] for j in held]
    return dict(geometry=digest(g),cases=[dict(id=i,split='train' if i<49 else 'test',share=.5+.55*u,
        ks=.5*100**v,depth=.8+w,heat=.8+.4*x) for i,(u,v,w,x) in enumerate(xs,1)])

def build_map(g,train):
    """Learn the residual of an adiabatic-tip fin model at each fixed station."""
    import math
    k=320
    w,t=g['width']*.001,g['wall']*.001
    ss=[]
    for i,(z,r,d,N) in enumerate(stations(g)):
        B=2*pi*r/N
        b=B-w
        matrix=[]; val=[]
        for obs in train:
            row=obs['sections'][i]
            h=row['h']
            D=d*obs['depth']
            m=sqrt(2*h/(k*b))
            fin=t/k+B/(h*(w+2*math.tanh(m*D)/m))
            x=log(h/1e5); y=log(obs['depth'])
            matrix.append([x**a*y**j for a in range(5) for j in range(5-a)])
            val.append(((row['wall']-row['bulk'])/row['q']-fin)*1e6)
        coef=np.linalg.lstsq(matrix,val,rcond=None)[0].tolist()
        ss.append(dict(z=z,r=r,d=d,N=N,coef=coef))
    p0=(g['supply']+g['back'])*5e4
    cp,state,H0=fluid(p0,g['inlet'])
    state.update(cp.PT_INPUTS,p0,937)
    # 201 equally spaced enthalpy nodes at the model pressure
    step=(state.hmass()-H0)/200
    props=[]
    for i in range(201):
        state.update(cp.HmassP_INPUTS,H0+step*i,p0)
        props.append([state.T(),state.rhomass(),state.viscosity(),state.Prandtl(),state.conductivity()])
    return dict(geometry=digest(g),step=step,props=props,stations=ss,conductivity=k,exponent=.4092585190571006)

def run_cases(g):
    import subprocess
    plan=design(g)
    write_result('thermal-design.json',plan)
    raw=[]
    for run in plan['cases']:
        if run['id']==49:
            model=build_map(g,raw)
            write_result('thermal-map.json',model)
        raw.append(dict(id=run['id'],split=run['split'],**solve(g,run['share'],run['ks'],run['depth'],run['heat'])))
    write_result('thermal-cases.json',dict(geometry=digest(g),cases=raw))
    subprocess.run(['node','thermal-test.js'],cwd=Path(__file__).resolve().parent,check=True)

def coupled_checks(g):
    import subprocess
    command="""const E=require('./evaluate.js'),g=require('./geometry.json'),table=require('../table.json'),cases=[]
for (const anchor of [true,false])for (const [mask,i] of [[-1,0],[-2,0],[65537,0],[1,0],[-1,7]]){
 const r=E(g,table,mask,i,.6,anchor)
 cases.push({anchor,mask,skin:table.skins[i],share:r.minShare,offsetK:r.offsetK,live:r.peak})
}
console.log(JSON.stringify(cases))"""
    cwd=Path(__file__).resolve().parent
    table=json.loads((ROOT/'table.json').read_text())
    if table['geometry']!=digest(g): raise ValueError('geometry mismatch')
    cases=json.loads(subprocess.check_output(['node','-e',command],cwd=cwd))
    baseline={}
    for run in cases:
        vals=[]; dps=[]; err=[]; rise=[]
        for factor in [1,2,4]:
            a=solve(g,run['share'],run['skin'],n=8*factor,refine=factor)
            vals.append(a['peak'])
            dps.append(a['loss'])
            err.append(a['energy'])
            peak=max(a['sections'],key=lambda s:s['wall'])
            rise.append(peak['wall']-peak['bulk'])
        if run['anchor'] not in baseline: baseline[run['anchor']]=vals
        delta=[x-y for x,y in zip(vals,baseline[run['anchor']])]
        diag=gci(vals)
        diag['relativeToRise']=diag['errorK']/rise[-1]
        pair=gci(delta)
        pair['coarseToFineK']=abs(delta[-1]-delta[0])
        alt=solve(g,run['share'],run['skin'],closure='handbook')
        ref=solve(g,run['share'],run['skin'])
        hot=max(ref['sections'],key=lambda s:s['wall'])
        run.update(rawPeak=diag,rawLossBar=dps,energy=err,pairedVsWhole=pair,ksPlusAtPeak=hot['plus'],
                   bulkExtrapolated=ref['bulk_extrapolation'],alternativeRawPeak=alt['peak'],
                   tableInterpolationK=run['live']-run['offsetK']-vals[0])
        print('paired',run['anchor'],run['mask'],run['skin'],diag['relativeToRise'],pair['errorK'],pair['coarseToFineK'],flush=True)
    write_result('thermal-checks.json',dict(geometry=digest(g),sectionN=[8,16,32],stations=[20,36,68],cases=cases))

if __name__=='__main__':
    import sys
    g=json.loads(Path(__file__).with_name('geometry.json').read_text())
    flags=set(sys.argv[1:])
    if not flags or 'all' in flags or 'verify' in flags:
        print(json.dumps(verify(g),indent=2))
    if 'all' in flags or 'cases' in flags: run_cases(g)
    if 'all' in flags or 'table' in flags: live_table(g)
    if 'all' in flags or 'checks' in flags: coupled_checks(g)
