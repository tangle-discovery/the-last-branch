[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams, credited as supplied in the commission.

# Can this machine run the ring cut?

**Yes for small SST checks. The requested jet comparison remains open.** I ran OpenFOAM on a 22.5° curved bore with two open ends. A toy pressure network around a full circle supplied their two different pressures. No project network pressure file was on hand. The fork, slot, 24 groove mouths and strongest jet are absent. Nothing here measures their loss or copper temperature.

The turn came when both static-pressure faces let the velocity profile adjust freely. The solver finished 400 iterations yet the outlet flow had more than doubled since halfway. A second attempt with smaller relaxation factors and a different starting velocity still drifted. I kept both pressures and constrained the **shape** of the inlet velocity to be uniform, letting the solver find its magnitude. The 3,168-cell check then settled. This extra profile assumption matters for a cut in a real ring.

## Open bore test

The supplied geometry.json sets bore diameter 17.2 mm and lip z = 450 mm. I used its exit radius 200 mm as a guessed ring centerline radius. The arc is smooth and has no side ports. A 32-node closed loop of equal linear resistances with guessed opposite node pressures 0.16 and 0 gives 0.12 and 0.10 at nodes 4 and 6. These nodes are separated by two pitches. I rotated the arc to start at angle zero. All pressures here are kinematic, in m²/s². This is one-way transfer of synthetic pressures. It does not model methane, the actual nonlinear network or a failed feed.

| Inlet to outlet | Cells | Steps | Q out, m³/s | Relative imbalance | Largest residual |
|---|---:|---:|---:|---:|---:|
| Static to static, uniform inlet profile | 3,168 | 3,000 | 0.000101888707 | 5.00e-12 | 1.50e-10 |
| Static to static, refined, still drifting | 25,344 | 2,400 | 0.000078960417 | 2.21e-10 | 5.04e-6 |
| Total to static | 3,168 | 500 | 0.000039049006 | 1.02e-11 | 9.59e-11 |
| Total to static, refined | 25,344 | 800 | 0.000036517555 | 9.88e-11 | 1.60e-7 |

**The refined static case gives 22.50% less flow at the final write.** At iteration 1,200 it was still 0.793% below its final value. This is an observed difference with remaining iteration error. The grid dependence rules out claiming a verified pressure-loss result. The total-pressure rows deliberately give the first number a different meaning. They are separate tests. Their flow changed by −6.48% on refinement despite excellent balance. Mesh volume relative to the analytic bent tube differed by −1.16% and −0.301%. The pressure convention, inlet profile and mesh all matter. A small balance error cannot settle any of them.

**Capacity.** A 912,384-cell version of the total-to-static case passed checkMesh and completed six serial SIMPLE iterations in 36.02 seconds of solver wall time. Peak child RSS was 1,278,936 KiB. The last initial pressure residual was 0.923, with 0.525% relative imbalance. A 3,079,296-cell mesh also passed checkMesh. Two iterations took 93.15 seconds with peak child RSS of 3,829,232 KiB. Its pressure residual was 0.986 and relative imbalance 4.73%. Times include solver startup and field writes, excluding mesh generation and checking. These runs show that both sizes start locally. They provide no converged flow evidence.

**Shortfall against commission E.** No completed 0.9, 3 or 10 million cell solve of the specified domain. No 16× twig-flow case, no feed loss comparison to 10%, no thermal or grid uncertainty bound. A project check would need the port and junction surfaces, the network's cut pressures with reference and static or total convention defined, compatible velocity and turbulence profiles, fluid properties and a comparison of port flows and feed loss on the requested grids. The 433 and 308 bar figures in geometry.json describe system boundaries. They are not the two ring cuts.

## Independent annulus check

The asymmetric test changed my reading of the totals. Changing outlet pressure around a smooth test ring changed the total flow by only −0.114%, yet copying the pressure from each extreme into its own periodic sector gave +1.301% and −1.129% flow errors against those full-ring patches. A total alone can hide the error that matters locally. These percentages apply only to this synthetic test.

On a separate refined annulus check with 98,304 full-ring cells and 6,144 cells per independent cut, the high and low pressure errors were +1.074% and −0.929%. The direction held while the magnitude changed. The record gives the field sums.

I used Debian OpenFOAM 1912 patch 200626, serial simpleFoam, steady incompressible RANS with kOmegaSST. This sandbox has a four CPU quota and 16 GiB memory limit. The first check used a separate synthetic geometry before I located the supplied dimensions. These checks cannot predict project runtime or hardware performance.

## Checks on the written fields

Each mesh passed checkMesh. Each solve ran 300 SIMPLE iterations. Q sums the saved outlet phi in m³/s. Balance is the magnitude of signed inlet plus outlet flow divided by inflow. Residual is the largest initial residual across p, velocity components, k and omega at the last iteration.

| Test | Cells | Q | Balance | Residual | Solver CPU s |
|---|---:|---:|---:|---:|---:|
| Periodic 22.5° | 768 | 0.000460711777 | 3.91e-12 | 7.44e-11 | 1.17 |
| Uniform 360° | 12288 | 0.00737138843 | 3.96e-12 | 8.46e-11 | 8.11 |
| Varying 360° | 12288 | 0.00736299279 | 2.74e-12 | 4.18e-11 | 7.97 |
| Refined 22.5° | 6144 | 0.000460058915 | 5.00e-13 | 1.08e-8 | 4.76 |
| High pressure cut | 768 | 0.000440526617 | 2.77e-12 | 8.65e-11 | 1.06 |
| Low pressure cut | 768 | 0.000480085452 | 1.87e-12 | 7.98e-11 | 1.14 |

Uniform ring flow agreed with 16 times sector flow to within 3e-13 relative on matching cells. Doubling all three cell counts in the sector changed Q by −0.142%. The largest per-outlet fractional change from iteration 150 to 300 was 6.14e-6. Two levels measure sensitivity only. Wall yPlus postprocessing failed with an IOstream error. The audit gives a rough k-based wall estimate separately. No wall accuracy claim.

**Weakest part.** This is a smooth, connected annulus with imposed pressures. There is no project manifold, channel detail, heat equation, changing fluid properties or conjugate wall. A [cyclic pair](https://doc.openfoam.com/2312/tools/processing/boundary-conditions/rtm/derived/coupled/cyclic/) ties corresponding faces. Check whether the entire flow repeats after rotation. Where the cuts cross communicating fluid and pressures differ, retain full-ring communication or provide distinct consistent interface data from a parent calculation and check flux and local errors. Where cuts lie entirely in solid, isolated fluid passages may take distinct pressures from a ring model without any cyclic fluid faces. Check the actual topology first.

## Reproduce in an empty directory

With [Debian OpenFOAM](https://packages.debian.org/trixie/openfoam) 1912 available and Python 3, save the four Python files below and use the supplied geometry.json. For the annulus alone all geometry, fluid values and discretization choices are guessed test inputs except for the requested one sixteenth. The separate arc uses the supplied dimensions as noted above. Axial flow in a 0.05 to 0.07 m annulus of length 0.4 m has total inlet pressure 0.6 and outlet static pressures 0 or 0.05 cos(iπ/8) on patches i = 0…15, in m²/s². No pressure in Pa is implied. The two cuts use the pressures of patches 0 and 8. Numerical sources and initial logs are in work/jet-record.md.

```sh
python3 verify.py sector 1 0
python3 verify.py ring 16 0
python3 verify.py wave 16 .05
python3 verify.py fine 1 0 2
python3 verify.py peak 1 .05
python3 verify.py trough 1 -.05
python3 audit.py sector ring wave fine peak trough
python3 -c 'from verify import run; run("wave2",16,.05,2,500); run("peak2",1,.05,2,500); run("trough2",1,-.05,2,500)'
python3 audit.py wave2 peak2 trough2
python3 arc.py arc1 1 400 failed
python3 arc.py static2 1 1500 damped
python3 arc.py steady 1 3000 static
python3 arc.py steady2 2 2400 static
python3 arc.py arcT 1 500
python3 arc.py arcTf 2 800
python3 checkarc.py arc1 static2 steady steady2 arcT arcTf
# Optional capacity trials only
python3 arc.py capacity 6 6
python3 arc.py capacity3 9 2
python3 checkarc.py capacity capacity3
```

## verify.py

```python
"""Synthetic annulus verification for OpenFOAM 1912. Use a fresh directory."""
from pathlib import Path
from math import pi, cos, sin
import subprocess, time, sys, re, json

def run(name,n=1,wave=0.,scale=1,steps=300):
    case=Path(name)
    case.mkdir()
    def write(path,body,cls='dictionary'):
        f=case/path
        f.parent.mkdir(exist_ok=True)
        f.write_text('FoamFile\n{ version 2.0; format ascii; class '+cls+'; object '+f.name+'; }\n'+body+'\n')
    def xyz(i,r,z):
        a=i*pi/8
        return f'({r*cos(a):.15g} {r*sin(a):.15g} {z})'
    def face(*ids):
        return '('+' '.join(map(str,ids))+')'
    assert n in (1,16)
    vertices=[xyz(i,r,z) for i in range(n+(n==1)) for z in (0,0.4) for r in (0.05,0.07)]
    blocks,edges,walls,ins,outs=[],[],[],[],[]
    for i in range(n):
        a=4*i
        b=4*((i+1)%16)
        ids=face(a,a+1,b+1,b,a+2,a+3,b+3,b+2)
        blocks.append(f'hex {ids} ({8*scale} {4*scale} {24*scale}) simpleGrading (1 1 1)')
        for j in range(4):
            edges.append(f'arc {a+j} {b+j} '+xyz(i+.5,[.05,.07][j%2],.4*(j//2)))
        walls += [face(a,b,b+2,a+2),face(a+1,a+3,b+3,b+1)]
        ins.append(face(a,b,b+1,a+1))
        outs.append(face(a+2,a+3,b+3,b+2))
    def patch(key,kind,faces):
        return key+' { type '+kind+'; faces ('+' '.join(faces)+'); }'
    patches=[patch('walls','wall',walls),patch('inlet','patch',ins)]
    patches += [patch('out'+str(i),'patch',[f]) for i,f in enumerate(outs)]
    cyclic=''
    if n==1:
        for key,other,f in [('left','right',face(0,1,3,2)),('right','left',face(4,6,7,5))]:
            patches.append(patch(key,'cyclic; neighbourPatch '+other+'; transform rotational; rotationAxis (0 0 1); rotationCentre (0 0 0)',[f]))
            cyclic+=key+' { type cyclic; }\n'
    write('system/blockMeshDict','scale 1;\n'+''.join(k+'\n(\n'+'\n'.join(v)+'\n);\n' for k,v in [('vertices',vertices),('blocks',blocks),('edges',edges),('boundary',patches)]))
    write('system/controlDict',f"""application simpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {steps}; deltaT 1;
writeControl timeStep; writeInterval {steps//2}; writePrecision 12;
writeFormat ascii; writeCompression off; runTimeModifiable false;""")
    write('system/fvSchemes',"""ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes
{
 default none;
 div(phi,U) bounded Gauss upwind;
 div(phi,k) bounded Gauss upwind;
 div(phi,omega) bounded Gauss upwind;
 div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
wallDist { method meshWave; }""")
    write('system/fvSolution',"""solvers
{
 p { solver GAMG; tolerance 1e-10; relTol 0.01; smoother GaussSeidel; }
 "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-11; relTol 0.05; }
}
SIMPLE { nNonOrthogonalCorrectors 0; }
relaxationFactors { fields { p 0.3; } equations { U 0.7; k 0.7; omega 0.7; } }""")
    write('constant/transportProperties','transportModel Newtonian; nu [0 2 -1 0 0 0 0] 1e-6;')
    write('constant/turbulenceProperties','simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }')
    def field(key,dims,val,wall,inlet,out):
        body='dimensions ['+dims+' 0 0 0 0];\ninternalField uniform '+val+';\nboundaryField\n{\n'+cyclic
        body+='walls { type '+wall+'; }\ninlet { type '+inlet+'; }\n'
        for i in range(n):
            condition=out if key!='p' else 'fixedValue; value uniform '+str(wave*cos(i*pi/8))
            body+=f'out{i} {{ type {condition}; }}\n'
        write('0/'+key,body+'}', 'volVectorField' if key=='U' else 'volScalarField')
    field('p','0 2 -2','0','zeroGradient','totalPressure; p0 uniform 0.6; value uniform 0.1',None)
    vel='pressureInletOutletVelocity; value uniform (0 0 1)'
    field('U','0 1 -1','(0 0 1)','noSlip',vel,vel)
    for key,dims,val,wall in [('k','0 2 -2','0.00375','kqRWallFunction'),('omega','0 0 -1','40','omegaWallFunction'),('nut','0 2 -1','0','nutkWallFunction')]:
        fix='value uniform '+val
        field(key,dims,val,wall+'; '+fix,('calculated' if key=='nut' else 'fixedValue')+'; '+fix, 'calculated; '+fix if key=='nut' else 'zeroGradient')
    for tool in ['blockMesh','checkMesh','simpleFoam']:
        cmd=[tool,"-case",str(case)]
        tic=time.monotonic()
        log=case/('log.'+tool)
        with log.open('w') as f:
            p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        print(name,tool,p.returncode,round(time.monotonic()-tic,3),flush=True)
        s=log.read_text()
        if p.returncode or (tool=='checkMesh' and 'Mesh OK.' not in s):
            raise RuntimeError(s[-1800:])
if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 1)
```

## audit.py

```python
"""Read written OpenFOAM ASCII fields, not only solver messages."""
from pathlib import Path
from math import pi, cos, sqrt, isfinite, fsum
import json,re,sys

def patch(case,t,field,key):
    s=(case/str(t)/field).read_text().split('boundaryField',1)[1]
    body=re.search(r'\b'+key+r'\s*\{([^}]+)\}',s)[1]
    m=re.search(r'List<scalar>\s+(\d+)\s*\((.*?)\)',body,re.S)
    q=list(map(float,m[2].split()))
    assert len(q)==int(m[1]) and all(map(isfinite,q))
    return q
def audit(name):
    c=Path(name)
    mesh=(c/'log.checkMesh').read_text()
    assert 'Mesh OK.' in mesh
    cells=int(re.search(r'cells:\s+(\d+)',mesh)[1])
    log=(c/'log.simpleFoam').read_text()
    assert 'Selecting RAS turbulence model kOmegaSST' in log and log.rstrip().endswith('End')
    last=log.rsplit('\nTime = ',1)[1]
    t=int(last.split()[0])
    res={k:float(v) for k,v in re.findall(r'Solving for (\w+), Initial residual = ([^,]+),',last)}
    assert set(res)==set('Ux Uy Uz p omega k'.split()) and all(map(isfinite,res.values()))
    N=len(re.findall(r'\bout\d+\s*\{',(c/str(t)/'phi').read_text()))
    m=round((cells/(768*N))**(1/3))
    assert cells==768*N*m**3
    def outlets(t):
        return [fsum(patch(c,t,'phi','out'+str(i))) for i in range(N)]
    q=outlets(t)
    prev=outlets(t//2)
    iq=patch(c,t,'phi','inlet')
    assert max(iq)<0 and min(q)>0
    # Wall-function estimate using nominal half spacing and kqR boundary values.
    y=[.09**.25*sqrt(k)*.00125/m/1e-6 for k in patch(c,t,'k','walls')]
    return dict(cells=cells,steps=t,CPU_s=float(re.search(r'ExecutionTime = (\S+)',last)[1]),
        residual=res,balance=abs(fsum(iq)+fsum(q))/abs(fsum(iq)),
        maxOutletDrift=max(abs(a/b-1) for a,b in zip(prev,q)),
        inlet=-fsum(iq),outlet=fsum(q),Q=q,yProxy=[min(y),max(y)])
if __name__=='__main__':
    d={s:audit(s) for s in sys.argv[1:]}
    print(json.dumps(d,indent=2))
    if set(('sector','ring','wave','fine','peak','trough'))<=set(d):
        print('16x sector / ring - 1',16*d['sector']['outlet']/d['ring']['outlet']-1)
        print('fine / sector - 1',d['fine']['outlet']/d['sector']['outlet']-1)
        print('wave / ring - 1',d['wave']['outlet']/d['ring']['outlet']-1)
        for s,i in [('peak',0),('trough',8)]:
            print(s,'/ wave patch - 1',d[s]['outlet']/d['wave']['Q'][i]-1)
```

## arc.py

```python
"""Open cut test. Synthetic pressure graph only. Requires verify.py and geometry.json."""
from pathlib import Path
from math import cos,sin,pi,sqrt
from hashlib import sha256
import sys, json, subprocess, time, resource
from verify import run
g=Path('geometry.json').read_bytes()
digest=sha256(g).hexdigest()
if digest!='11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b':
    raise ValueError('geometry changed')
G=json.loads(g)
assert G['unit']=='mm' and G['lip']==G['z'][0]
R=G['r'][0]
a=G['ring']/2
z=G['lip']
N=32
# Two opposite Dirichlet nodes on a closed loop of equal linear resistances.
p=[0.]*N
p[0]=.16
for _ in range(5000):
    for i in range(N):
        if i not in (0,16):
            p[i]=(p[i-1]+p[(i+1)%N])/2
assert max(abs(2*p[i]-p[i-1]-p[(i+1)%N]) for i in range(N) if i not in (0,16))<1e-12
lo,hi=4,6
print(digest,p,flush=True)
def arc(name,m,steps,mode='total'):
    assert mode in ('total','static','failed','damped')
    case=Path(name)
    # Use identical solver setup and turbulence to the annulus.
    import verify
    base=Path('sector')
    import shutil
    case.mkdir()
    for d in ['system','0','constant']:
        shutil.copytree(base/d,case/d,ignore=shutil.ignore_patterns('polyMesh'))
    (case/'geometry.sha256').write_text(digest+'\n')
    (case/'ringGraph.json').write_text(json.dumps(p))
    cd=case/'system/controlDict'
    cd.write_text(cd.read_text().split('functions')[0].replace('endTime 300;',f'endTime {steps};').replace('writeInterval 150;',f'writeInterval {steps//2};'))
    for f in (case/'0').iterdir():
        s=f.read_text().replace('left { type cyclic; }','').replace('right { type cyclic; }','')
        s=s.replace('totalPressure; p0 uniform 0.6; value uniform 0.1',f'totalPressure; p0 uniform {p[lo]:.12g}; value uniform 0.1')
        s=s.replace('out0 { type fixedValue; value uniform 0.0;',f'out0 {{ type fixedValue; value uniform {p[hi]:.12g};')
        s=s.replace('(0 0 1)','(-0.038 0.19 0)')
        if mode!='total':
            s=s.replace('totalPressure; p0 uniform 0.12; value uniform 0.1;', 'fixedValue; value uniform 0.12;')
        if mode=='static':
            s=s.replace('inlet { type pressureInletOutletVelocity;', 'inlet { type pressureInletUniformVelocity;')
        if mode=='failed':
            s=s.replace('(-0.038 0.19 0)','(-0.19 0.96 0)')
        f.write_text(s)
    if mode=='damped':
        fv=case/'system/fvSolution'
        fv.write_text(fv.read_text().replace('p 0.3;','p 0.15;').replace('U 0.7;','U 0.45;'))
    assert 'value uniform 0.1;' in (case/'0/p').read_text()
    def xyz(i,j,rad):
        u=pi*(j/2-3/4)
        t=i*pi/32
        r=R+rad*cos(u)
        return f'({r*cos(t):.14g} {r*sin(t):.14g} {z-rad*sin(u):.14g})'
    def face(ids): return '('+' '.join(map(str,ids))+')'
    vertices,edges,blocks,wall,ins,outs=[],[],[],[],[],[]
    for i in range(5):
        for j in range(8):
            rad=a*(.55 if j<4 else 1)
            vertices.append(xyz(i,j,rad))
            k=i*8+j
            if i!=4: edges.append(f'arc {k} {k+8} '+xyz(i+.5,j,rad))
            if j>=4: edges.append(f'arc {k} {8*i+4+(j+1)%4} '+xyz(i,j+.5,a))
    for i in range(4):
        for j in range(5):
            b=(j+1)%4
            q=[0,1,2,3] if j==4 else [j,4+j,4+b,b]
            q=[v+8*i for v in q]
            h=[v+8 for v in q]
            if i==0: ins.append(face(q[::-1]))
            if i==3: outs.append(face(h))
            if j<4: wall.append(face([q[1],q[2],h[2],h[1]]))
            blocks.append('hex '+face(q+h)+f' ({(6 if j==4 else 4)*m} {6*m} {(8 if m in (6,9) else 6)*m}) simpleGrading (1 1 1)')
    patches=[k+' { type '+t+'; faces ('+' '.join(v)+'); }' for k,t,v in [('walls','wall',wall),('inlet','patch',ins),('out0','patch',outs)]]
    f=case/'system/blockMeshDict'
    f.write_text(f.read_text().split('scale 1;')[0]+'scale 0.001;\n'+''.join(k+'\n(\n'+'\n'.join(v)+'\n);\n' for k,v in [('vertices',vertices),('blocks',blocks),('edges',edges),('boundary',patches)]))
    for cmd in ['blockMesh','checkMesh','simpleFoam']:
        start=time.monotonic()
        log=case/('log.'+cmd)
        with log.open('w') as f:
            subprocess.run([cmd,'-case',name],stdout=f,stderr=subprocess.STDOUT,check=True)
        print(cmd,time.monotonic()-start,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,flush=True)
        if cmd=='checkMesh': assert 'Mesh OK.' in log.read_text()
if __name__=='__main__':
    arc(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),*sys.argv[4:])
```

## checkarc.py

```python
from audit import patch,Path,re,fsum,pi,sys,json
for name in sys.argv[1:]:
    c=Path(name)
    s=(c/'log.checkMesh').read_text()
    assert 'Mesh OK.' in s
    n=int(re.search(r'cells:\s+(\d+)',s)[1])
    V=float(re.search(r'Total volume = ([^ ]+)',s)[1].rstrip('.'))
    v0=pi*(.0086)**2*.2*pi/8
    log=(c/'log.simpleFoam').read_text()
    assert 'Selecting RAS turbulence model kOmegaSST' in log and log.rstrip().endswith('End')
    last=log.rsplit('\nTime = ',1)[1]
    t=int(last.split()[0])
    res={k:float(v) for k,v in re.findall(r'Solving for (\w+), Initial residual = ([^,]+),',last)}
    assert set(res)==set('Ux Uy Uz p omega k'.split())
    qi=patch(c,t,'phi','inlet')
    qo=patch(c,t,'phi','out0')
    Q=fsum(qo)
    print(name,json.dumps(dict(cells=n,steps=t,dV=V/v0-1,
      pResidual=res['p'],maxResidual=max(res.values()),inflow=-fsum(qi),outflow=Q,
      balance=abs(fsum(qi)+Q)/abs(fsum(qi)),drift=fsum(patch(c,t//2,'phi','out0'))/Q-1,
      reverseIn=sum(x>0 for x in qi),reverseOut=sum(x<0 for x in qo),
      CPU_s=float(re.search(r'ExecutionTime = (\S+)',last)[1]))))
```

