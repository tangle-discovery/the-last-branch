# The coldest answer costs more pressure than the file allows

The rough groove looked cooler until I checked the pressure needed to carry the specified mass. With methane properties evaluated at 433 bar along the whole path, **50 µm costs 250.90 bar in friction alone**. The file gives 433 − 308 = 125 bar for the whole circuit. A pressure calculation that updates the properties fails before the outlet. The low temperature in the fixed pressure calculation cannot stand as a coupled prediction.

| Equivalent sand grain | Copper peak with rough Gnielinski | Peak with smooth heat transfer at same drag | Friction | Acceleration | Static drop |
|---|---:|---:|---:|---:|---:|
| 0.5 µm, coupled | 989.9 K | 1147.2 K | 74.98 bar | 33.64 bar | 108.62 bar |
| 50 µm, coupled | unresolved | unresolved | unresolved | unresolved | unresolved |
| 0.5 µm, 433 bar property check | 997.9 K | 1150.4 K | 67.35 bar | 23.61 bar | 90.96 bar |
| 50 µm, 433 bar property check | 755.6 K | 1150.4 K | 250.90 bar | 23.61 bar | 274.51 bar |

At 0.5 µm the coupled path absorbs 10.4315 MW. Methane reaches 331.83 K at the throat and 479.60 K at the outlet. The outlet is at 324.38 bar. The smallest pressure on the path is 312.57 bar because deceleration can recover static pressure. All completed scans peak at z = 0. I scanned at up to 2 mm axial spacing with 10 cells per half-width and per wall or rib height, then refined the hottest section to 80.

At 50 µm the coupled path falls below 308 bar at z = +38 mm. **Friction to the throat alone reaches 143.58 bar**. Acceleration adds 65.32 bar. At the throat the fluid is at 224.11 bar and 317.76 K. The local copper estimate is 734.1 K with rough heat transfer or 1137.9 K with smooth heat transfer. Neither is a peak for a completed path. Iteration fails near −21 mm on the finer grids. The failure of an iteration does not establish physical choking.

The property checks use fixed pressure for CoolProp and still vary enthalpy. Their pressure sums are diagnostics. No measured peak or pressure loss is on file.

## What changes the answer

**The weakest assumption is that additional drag transfers heat as effectively as the same friction factor in Gnielinski.** In the 0.5 µm case, switching just that assumption changes the refined peak by 157.3 K. This crosses the file's 1000 K line. The comparison does not settle which side the copper is on. Neither heat law is validated here for rough rectangular passages with a large temperature gradient. Equivalent sand grain is a drag parameter. A measured surface profile is not on file.

* The rough heat law uses the full Darcy factor in Gnielinski. The separate heat law uses a smooth Colebrook factor there and preserves actual rough drag in momentum. The script calls these `h` and `hs`. Bulk Reynolds number spans 97,725 to 2,607,892 and Prandtl number spans 0.846 to 1.902 for 0.5 µm. The heat law uses bulk properties only.
* For 0.5 µm, changing the film coefficient alone by ±20% gives 938.3 to 1068.7 K on the 10-cell scan. Changing drag alone by ±20% gives 90.74 to 127.48 bar of static drop. Changing conductivity from 300 to 350 W/(m K) gives 1012.8 to 960.3 K at the throat on the 40-cell grid. These perturbations are guessed sensitivity tests. A statistical interval is not on file.
* Moving every count switch to the beginning or end of its interval gives 109.18 or 97.90 bar at 0.5 µm on the 4 mm grid. Both 50 µm marches still fail. Their fixed pressure friction estimates span 223.43 to 261.89 bar.
* Agent numerical checks at 0.5 µm give 992.02, 990.53, 990.03 and 989.86 K at 10, 20, 40 and 80 cells respectively. Last change 0.17 K. Axial steps up to 4, 2, 1 and 0.5 mm give 108.6293, 108.6230, 108.6213 and 108.6209 bar. Maximum coolant energy residual at 2 mm is 0.0083 W rounded up. The refined section heat imbalance is below 3 × 10⁻¹² relative. These check numerical consistency only.

## Record

I used the supplied geometry.json, SHA-256 `11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b`. Its reference values were visible. I wrote the section and energy solver before seeing the file. Neither peak nor loss enters any calculation. This is an independent calculation with no blind commitment. The file lists 968 K and 86 bar. Its pressure stations and treatment of acceleration are not on file, so the 86 bar value has no unique comparison.

* The file supplies z, radius, counts, depth, 1.3 mm width, 0.7 mm wall, 9.13 kg/s total, 433 bar absolute supply, 308 bar back pressure, 136 K inlet and 112 MW/m² throat flux. The task specifies flux multiplied by (40 mm / radius)^1.8 on the curved hot area. Flow goes from z = 450 to −210 mm. The file calls the axial profile, chamber length, count transitions and intermediate depths guesses.
* I guessed pure methane, a constant copper conductivity of 320 W/(m K), equal flow per passage, rectangular channels, linear radius and depth between stations and count jumps at the midpoints. Width is measured at the floor. No outside pressure losses, bend or junction losses, mixing losses, face leakage, gravity, axial conduction, radiation or roof heat path. This is a channel estimate only.
* The finite volume section covers half a pitch. It spreads heat through a curved base into a constant-width rib, cools the floor and sides with a common film coefficient and insulates the rib tip. Pressure integrates Darcy drag plus mass flux times velocity change. Static enthalpy plus kinetic energy increases by integrated heat divided by total mass flow. The inlet is prescribed. Back pressure is a comparison, not a second condition enforced at fixed mass.
* The [CoolProp low level interface](https://coolprop.org/coolprop/LowLevelAPI.html) supplies enthalpy, density, transport properties and temperature. [Colebrook](https://fluids.readthedocs.io/fluids.friction.html#fluids.friction.Colebrook) gives the Darcy factor. [Gnielinski](https://ht.readthedocs.io/en/release/_modules/ht/conv_internal.html#turbulent_Gnielinski) gives the bulk film coefficient. The two roughnesses come from the task. The mesh and convergence tolerances are my numerical choices.

## Run

Save this block as `second.py`. I used Python 3.12, CoolProp 8.1.0, NumPy 2.5.5 and SciPy 1.18.1. Run `python second.py geometry.json --grid --splits` for all checks. The shorter `python second.py geometry.json` runs the main cases, refinement and sensitivities. The pressure iteration stops if a trial drops below methane critical pressure or fails to converge.

```python
"""Independent sectional thermal and hydraulic calculation. SI throughout."""
import json, sys
from pathlib import Path
from math import pi, log10, sqrt
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import CoolProp.CoolProp as CP

def darcy(Re, ed):
    if Re < 3000 or not 0 <= ed < 1:
        raise ValueError(f"Outside assumed turbulent regime: Re={Re}, e/D={ed}")
    y = 6.0
    for _ in range(20):
        y = -2*log10(ed/3.7 + 2.51*y/Re)
    return y**-2

def film(Re, Pr, f, k, dh):
    return k/dh*(f/8)*(Re-1000)*Pr/(1+12.7*sqrt(f/8)*(Pr**(2/3)-1))

def copper(w, b, depth, t, k, h, n, r=None):
    """Half a pitch from groove centre to rib centre, per metre of path.
    Return peak and mean hot-face rise per W/m2 and relative heat imbalance.
    Curved wall up to the channel floor, then a constant-width rib. Adiabatic outer end and both symmetry planes.
    """
    nx = 2*n
    dx = np.repeat([w/(2*n), b/(2*n)], n)
    dz = np.repeat([t/n, depth/n], n)
    faces = np.ones(nx+1)
    if r is not None:
        faces[:n+1] = np.linspace(r/(r+t),1,n+1)
    ratios = (faces[1:]+faces[:-1])/2
    index = np.full((nx,nx),-1,int)
    index[:n,:] = np.arange(n*nx).reshape(n,nx)
    index[n:,n:] = n*nx + np.arange(n*n).reshape(n,n)
    size = 3*n*n
    rows,cols,vals = [],[],[]
    def edge(a,c,g):
        rows.extend((a,c,a,c))
        cols.extend((a,c,c,a))
        vals.extend((g,g,-g,-g))
    rhs = np.zeros(size)
    rhs[:nx] = dx*faces[0]
    sink = np.zeros(size)
    for z,x in zip(*np.where(index>=0)):
        a = index[z,x]
        if x+1<nx:
            edge(a,index[z,x+1],2*k*dz[z]/(ratios[z]*(dx[x]+dx[x+1])))
        if z+1<nx and index[z+1,x]>=0:
            edge(a,index[z+1,x],2*k*dx[x]*faces[z+1]/(dz[z]+dz[z+1]))
        if z==n-1 and x<n:
            sink[a] = dx[x]/(1/h+dz[z]/(2*k))
        if z>=n and x==n:
            sink[a] = dz[z]/(1/h+dx[x]/(2*k))
    ids = list(range(size))
    mat = coo_matrix((vals+list(sink),(rows+ids,cols+ids)),shape=(size,size))
    u = spsolve(mat.tocsr(),rhs)
    hot = u[:nx] + dz[0]/(2*k)
    return max(hot), np.average(hot,weights=dx), abs(sink@u/rhs.sum()-1)

def march(x, r, q, w, b, d, t, N, mdot, pin, tin, fluid, eps, friction_scale=1., fixed=False, back=0.):
    """Stations in direction of coolant flow. Returns arrays at nodes."""
    state = CP.AbstractState("HEOS",fluid)
    state.update(CP.PT_INPUTS,pin,tin)
    hin = state.hmass()
    G = mdot/(N*w*d)
    D = 2*w*d/(w+d)
    ds = np.hypot(np.diff(x),np.diff(r))
    power = pi*(q[1:]*r[1:]+q[:-1]*r[:-1])*ds
    heat = np.r_[0.,np.cumsum(power)]
    E = hin + (G[0]/state.rhomass())**2/2 + heat/mdot
    def point(i,p,v):
        H = E[i] - v*v/2
        state.update(CP.HmassP_INPUTS,H,p)
        if state.phase()==CP.iphase_twophase:
            raise ValueError("Two-phase flow outside model")
        rho, mu = state.rhomass(), state.viscosity()
        pr, k = state.Prandtl(), state.conductivity()
        re = G[i]*D[i]/mu
        f = darcy(re,eps/D[i])
        h = film(re,pr,f,k,D[i])
        hs = film(re,pr,darcy(re,0),k,D[i])
        return (G[i]/rho, friction_scale*f*G[i]**2/(2*rho*D[i]), state.T(), rho, re, pr, f, h, hs, state.hmass())
    v0 = G[0]/state.rhomass()
    rows = [(*point(0,pin,v0),pin,0.,0.)]
    for i in range(1,len(x)):
        vprev, gradprev = rows[-1][:2]
        pprev = rows[-1][-3]
        v,p = vprev,pprev
        for _ in range(60):
            z = point(i,p,v)
            df = ds[i-1]*(gradprev+z[1])/2
            da = (G[i]+G[i-1])*(z[0]-vprev)/2
            pn = pin if fixed else pprev-df-da
            if pn<state.p_critical():
                raise ValueError(f"Pressure iterate below critical near z={x[i]*1000:.3f} mm, "
                                 f"previous z={x[i-1]*1000:.3f} mm P={pprev/1e5:.3f} bar")

            if abs(pn-p)<1e-9*p and abs(v-z[0])<1e-9*v:
                break
            v,p = z[0],pn
        else:
            raise ValueError(f"March did not converge near x={x[i]}")
        if not fixed and pprev>=back>pn:
            print("below back pressure",eps,"z_mm",x[i]*1e3,"P_bar",pn/1e5)
        rows.append((*z,pn,df,da))
    keys = "v grad T rho Re Pr f h hs H P df da".split()
    data = dict(zip(keys,np.asarray(rows).T))
    data['heat'] = heat
    data['D'] = D
    data['resid'] = mdot*(data['H']+data['v']**2/2-E)
    data['momentum_resid'] = pin-data['P'][-1]-sum(data['df'])-sum(data['da'])
    return data

def thermal(x,r,q,w,b,d,t,N,k,z,n,key="h",scale=1.):
    # The curved hot face area is included in copper().
    flux = q
    result = np.array([copper(*a,n,r=ri) for ri,*a in zip(r,w,b,d,t,k,z[key]*scale)])
    top = z["T"] + flux*result[:,0]
    avg = z["T"] + flux*result[:,1]
    i = top.argmax()
    return dict(peak_K=float(top[i]), x_mm=float(x[i]*1000),
                bulk_at_peak_K=float(z["T"][i]), mean_at_peak_K=float(avg[i]),
                film_at_peak=float(z[key][i]*scale), balance=float(result[:,2].max()))

def layout(g,step=4.,split=.5):
    # Keep both faces of each count jump. Zero length means zero heat and friction.
    stations = []
    for i,(a,b) in enumerate(zip(g["z"],g["z"][1:])):
        count, nxt = g["count"][i:i+2]
        cuts = [(0,split,count),(split,1,nxt)] if count!=nxt else [(0,1,count)]
        for lo,hi,num in cuts:
            if lo == hi:
                continue
            n = int(np.ceil((hi-lo)*abs(b-a)/step))
            for f in np.linspace(lo,hi,n+1):
                stations.append([a+f*(b-a), *[(1-f)*g[k][i]+f*g[k][i+1]
                                              for k in ("r","depth")],num])
    x,r,d,N = np.array(stations).T
    q = g["heat"]*1e6*(40/r)**1.8
    x,r,d = x*.001,r*.001,d*.001
    w,t = (np.full_like(x,g[k]*.001) for k in ("width","wall"))
    b = 2*pi*(r+t)/N-w
    if min(b)<=0:
        raise ValueError("Nonpositive rib")
    return x,r,q,w,b,d,t,N

def refine(x,r,q,w,b,d,t,k,z):
    i = int(np.argmin(abs(x)))
    for m in (10,20,40,80):
        for key in ("h","hs"):
            peak,avg,res = copper(w[i],b[i],d[i],t[i],k[i],z[key][i],m,r[i])
            print("throat",m,key,"K",z["T"][i]+q[i]*peak,"residual",res,flush=True)
    for kval in (300.,350.):
        peak,avg,res = copper(w[i],b[i],d[i],t[i],kval,z['h'][i],40,r[i])
        print("throat conductivity",kval,"peak_K",z["T"][i]+q[i]*peak)

def run(g,n=10,step=2.,split=.5,extra=True):
    x,r,q,w,b,d,t,N = layout(g,step,split)
    k = np.full_like(x,320.)
    args = (x,r,q,w,b,d,t,N,g["mass"],g["supply"]*1e5,g["inlet"],"Methane")
    for um in [.5,50]:
        try:
            z = march(*args,um*1e-6,back=g["back"]*1e5)
        except ValueError as err:
            print("Coupled march stopped",um,str(err))
            if extra:
                j = int(np.argmin(abs(x)))+1
                try:
                    part = march(*(a[:j] for a in args[:8]),*args[8:],um*1e-6)
                except ValueError as err2:
                    print("No throat state",err2)
                    continue
                print("Partial path to throat only",um,"P_bar",part["P"][-1]/1e5,
                      "T_K",part["T"][-1],"friction_bar",sum(part["df"])/1e5,
                      "accel_bar",sum(part["da"])/1e5)
                refine(x,r,q,w,b,d,t,k,part)
            continue
        print("roughness_um",um,"power_W",z['heat'][-1],"Tout_K",z['T'][-1],
              "static_drop_Pa",z['P'][0]-z['P'][-1],"friction_Pa",z['df'].sum(),
              "acceleration_Pa",z['da'].sum(),"energy_residual_W",max(abs(z['resid'])))
        print("momentum_residual_Pa",z['momentum_resid'])
        print("relative_roughness", min(um*1e-6/z['D']), max(um*1e-6/z['D']))
        for field in ['Re','Pr','D','v','h','rho','T','P']:
            print(field,min(z[field]),max(z[field]))
        for key in ['h','hs']:
            print(key,thermal(x,r,q,w,b,d,t,N,k,z,n,key),flush=True)

        if extra:
            refine(x,r,q,w,b,d,t,k,z)
        if not extra:
            continue
        for scale in [.8,1.2]:
            print("film x",scale,thermal(x,r,q,w,b,d,t,N,k,z,n,'h',scale),flush=True)
            try:
                zm = march(*args,um*1e-6,scale)
            except ValueError as err:
                print("friction x",scale,str(err))
                continue
            print("friction x",scale,"static_drop_Pa",zm['P'][0]-zm['P'][-1],"friction_Pa",zm['df'].sum())

    for um in [.5,50]:
        z = march(*args,um*1e-6,fixed=True)
        print("constant pressure screen",um,"Tout_K",z['T'][-1],"friction_bar",sum(z['df'])/1e5,
              "accel_bar",sum(z['da'])/1e5, "net_bar",sum(z['da']+z['df'])/1e5)
        for key in ['h','hs']:
            print(key,thermal(x,r,q,w,b,d,t,N,k,z,n,key),flush=True)

        if extra:
            refine(x,r,q,w,b,d,t,k,z)

if __name__ == '__main__':
    g = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'geometry.json').read_text())
    run(g)
    if "--grid" in sys.argv:
        for step in (4.,2.,1.,.5):
            coords = layout(g,step)
            for um in [.5,50]:
                try:
                    z = march(*coords,g["mass"],g["supply"]*1e5,g["inlet"],
                              "Methane",um*1e-6,back=g["back"]*1e5)
                    print("grid",step,um,z["heat"][-1],sum(z["df"]+z["da"])/1e5)
                except ValueError as err:
                    print("grid",step,um,err)
    if "--splits" in sys.argv:
        for split in (0.,1.):
            print("switch fraction",split)
            run(g,6,4.,split,False)
```
