"""Open-data attribution only. No new blind scores or adjusted coefficients."""
import csv, math, hashlib, json
from pathlib import Path
from scipy.optimize import brentq
import CoolProp.CoolProp as cp
from thermal import darcy
root=Path(__file__).resolve().parent.parent
assert hashlib.sha256((root/'frozen.md').read_bytes()).hexdigest()=='77b924a6cb7d808ad25d40073cd93a76335a450279ed50fc75f73d2ee630584a'
# Table 6 and Table 1, DLR. No engine parameters are used in these reference cases.
cases=[(1.2,2,20.1,138.6,84.6,78.1,14.5,13.7,14.7),(.8,2.8,15,139.5,84.5,77.8,13.3,14.2,12.5),(.3,9,11,139.1,82.9,78.,11.4,12.5,14.9),(.5,4.6,11.3,139.8,83.5,78.6,16.,13.9,13.8)]
ref=list(csv.DictReader((root/'misses.csv').open()))
obs={(r['quantity'].split()[0],int(r['point'].split()[0])):float(r['observed']) for r in ref if r['quantity'].endswith('wall, K') and r['observed']}
rows=[]
for n,case in enumerate(cases,1):
    w,d,M,T,Pi,Po,q0,q1,q2=case
    sig=hashlib.sha256(json.dumps([case,1.4,1.1,350,.5,200]).encode()).hexdigest()
    w*=.001;d*=.001;M*=.001
    D=2*w*d/(w+d);G=M/(w*d);b=w+.0014
    for mode in ['constant','inverse_flux','inverse_flux_and_taps']:
        state=cp.AbstractState('HEOS','Methane');P=Pi*1e5;state.update(cp.PT_INPUTS,P,T);H=state.hmass()
        for j in range(201):
            if mode.endswith('taps'):P=1e5*(Pi+(Po-Pi)*j/200)
            state.update(cp.HmassP_INPUTS,H,P)
            rho=state.rhomass();R=G*D/state.viscosity();Pr=state.Prandtl()
            fs=darcy(R);f=darcy(R,.5e-6/D)
            Nu=fs/8*(R-1000)*Pr/(1+12.7*math.sqrt(fs/8)*(Pr**(2/3)-1))*(f/fs)**.4092585190571006
            h=Nu*state.conductivity()/D
            q=1e6*(q0 if mode=='constant' else q1+(q2-q1)*j/200)
            def wall(c):
                md=d*math.sqrt(2*c/(350*(b-w)))
                return state.T()+q*(.0011/350+b/(c*(w+2*d*math.tanh(md)/md)))
            key=('S'+str(n),j)
            if key in obs:
                y=obs[key];needed=brentq(lambda c:wall(c)-y,1,1.e9)
                rows.append(dict(geometry=sig,case=key[0],mode=mode,mm=j,bulk_K=state.T(),bar=P/1e5,flux_W_m2=q,h_W_m2K=h,model_K=wall(h),observed_K=y,miss_K=wall(h)-y,implied_h_over_model=needed/h))
            H+=.001*b*(q if mode=='constant' else q+1e6*(q2-q1)/400)/M
            state.update(cp.HmassP_INPUTS,H,P)
            P-=f*.001*G*G/(2*D*rho)+G*G*(1/state.rhomass()-1/rho)
with (root/'probes.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
