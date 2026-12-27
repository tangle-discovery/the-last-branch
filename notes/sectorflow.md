# Which side feeds the grooves under a closed tip?

**The answer changed sides when I refined the mesh.** With tip 0 closed, the coarse calculation got nearly twice as much help from the left as from the right. On the second mesh the right supplied more, as the network predicts. I imposed the parent rate and all 24 mouth rates from the network. Only the split at the open cuts and the pressure needed to deliver those flows are independent checks.

The full network gives **0.15251 bar** of feed drop for the part inside this cut. The tighter coarse calculation gives 0.23668 bar, 55.2% higher. At 1,200 iterations on the next mesh the drop was **0.16344 bar**, 7.17% higher. The 10% check remains open. With the same settings, refinement changed the drop by 28.3% and the second mesh missed the mass threshold.

## What is connected

The 22.5° mesh covers the end of parent 16, the fork, both daughter passages 32 and 33, the open curved bore, a continuous slot and 24 separate short grooves. Daughter 32 ends blind before the ring. Daughter 33 supplies one jet. The entire fluid mesh is one connected region. The first trial passed checkMesh but an audit found two extra faces on one outlet. I fixed the selector and separated the inlet passage from the upstream groove stubs. The replacement has two faces per mouth on the smallest grid.

I ran the supplied Node code on the original inputs with mask -2, all 384 sites, anchored skin index 0 and K = 0.6. The closed tip has zero supply. Its sibling carries 0.381021 kg/s. The mouths take 0.570622 kg/s. The ring supplies the rest. The full system network loss is 86.008512 bar. Only the final 9 mm of axial parent span and its downstream sector enter this CFD test.

## The pressure check

Network static pressures halfway along arcs 377 and 17 are 432.35244883 and 432.35290929 bar. The left value is the reference. The first test imposed these directly with a uniform velocity profile. The right cut reversed and the left inflow rose from 0.325 to 0.759 kg/s between steps 300 and 1,200. I kept that failed run. For the next test I added a velocity head from the round bore area and each predicted arc mass to the static pressures and let the velocity profile adjust. Both the pressure convention and profile changed. At an inward face the solver subtracts the local velocity head from this total. It uses the supplied value directly at an outward face. Flow can cross one cut in both directions. This is a one way transfer.

| Run | Cells | Steps | Left / right inward kg/s | Feed drop bar | Largest residual | Mass error |
|---|---:|---:|---:|---:|---:|---:|
| Network | | | 0.07291 / 0.11669 | 0.15251 | | |
| A static | 16,785 | 1,200 | 0.75895 / −0.56850 | 0.27552 | 1.89e-2 | 1.48e-3 |
| B total | 16,785 | 1,200 | 0.12760 / 0.06201 | 0.22794 | 7.35e-5 | 4.25e-6 |
| D total, tighter | 16,785 | 2,000 | 0.12592 / 0.06369 | 0.23668 | 4.34e-5 | 1.17e-8 |
| C total | 128,077 | 1,200 | 0.07461 / 0.11499 | 0.16344 | 3.91e-3 | 6.63e-6 |

The residual column takes the largest initial residual in the final SIMPLE step across pressure, three velocity components, k and omega. Mass error divides absolute net signed boundary flux by total mouth flow. D's feed drop changed from 0.2366775 to 0.2366766 bar over the last 500 steps. It passed a 1e-6 mass check, yet changing solver settings from B to D shifted the answer. Small drift alone cannot establish convergence.

B and C share settings and iteration count. Between steps 900 and 1,200 the C drop fell from 0.16447 to 0.16344 bar. At the final write 152 of 499 left faces and 104 of 499 right faces still carried outward flow even though both net flows were inward. The result depends on how the cuts handle that exchange.

The feed comparison uses flux weighted static pressure at the parent plane and volume weighted static pressure in one pitch of the circular bore at site 12. The network sum is 0.000304 bar of parent friction plus 0.152207 bar of daughter friction, fork and mixing. Moving the D sample one pitch each way gives drops of 0.27005 and 0.23139 bar. Including the parent velocity head gives 0.27108 bar to the central static sample. On C the adjacent samples give 0.18788 and 0.15943 bar. A single network node cannot describe the pressure variation around the jet.

**A different question is what the whole cut costs.** In D, summing pressure work over the parent, both cuts and all mouths gives a static equivalent of 1.13787 bar. Including mean velocity head on each face gives 0.63197 bar. On C the two figures were 1.04757 and 0.54128 bar. Each sum uses minus outward mass times pressure divided by the mouth mass flow. The network equivalent from the same cut to the slot is 0.107657 bar. Its edge and boundary sums agree within 1e-12 bar. CFD includes the turn, contraction and short groove stubs beyond the network slot. The extra loss cannot all be assigned to the fork.

## When one jet carries sixteen shares

With only tips 1 and 3 open around the full ring, just tip 1 lies inside the section. Its 4.565 kg/s is exactly sixteen nominal shares. The same network calculation gives 21.892 bar from the parent to that ring node. The cut pressures now drive net exports. With fixed static pressure on both cuts, the left cut reversed and the feed drop climbed from 32.44 to 47.12 bar over steps 400 to 1,600. I rejected that result.

I then kept those static pressures on outgoing faces and subtracted a velocity head on faces with inward flow. The feed drop changed from 32.59899 to 32.59902 bar over steps 1,800 to 2,400. Its last residual maximum was 2.14e-5 and mass error was 1.25e-8. On 16,785 cells the drop was 32.599 bar, **48.9% above the network**. The left and right exports were 1.779 and 2.213 kg/s. The network expected 3.836 and 0.155 kg/s. Even a settled local loss can come with a very different split. The most extreme extra check, mask 2 with only tip 1 open, also drifted under static cuts. See the record.

## Grid shortfall

| Requested | Actual cells | SST steps | Solver CPU s | Largest residual | Mass error |
|---|---:|---:|---:|---:|---:|
| 0.9 million | 904,909 | 4 | 53.13 | 0.387 | 0.0447 |
| 3 million | 3,074,495 | 2 | 97.06 | 0.562 | 0.00166 |
| 10 million | 10,014,823 counted in mask | none | not on file | not on file | not on file |

Both startup meshes passed checkMesh as a single region. Solver wall times were 66.11 and 98.55 s. Peak child RSS was 1,330,288 and 3,991,092 KiB. I stopped at a count for the largest grid under the 16 GiB sandbox limit. Its memory use is unknown.

The 16,785 cell grid has one cell across a groove. The 128,077 cell grid has two. The wall diagnostic failed. A k based estimate in run D has median y+ about 585. The internal flux check near z 434 mm found 0.38102052 kg/s in the live branch and 1.5e-10 kg/s in the capped one. This checks the connection only.


No converged result on 0.9, 3 or 10 million cells. Grid uncertainty, measured wall resolution, two way coupling, thermal effects and validation are open. Shapes are stepped approximations. Slot placement and the closure are guessed. The separate sectorflow-record.md gives origins, hashes, numerical choices and saved field checks.

## Repeat the calculation

Save the three files below together. Use Node 22, Python with NumPy and OpenFOAM 1912 with checkMesh and simpleFoam on PATH. Each deck command creates a fresh case and runs it. Replace inputs with the folder containing geometry.json, table.json, network.js, evaluate.js and shape.js. The audit writes audit.json inside each case. The two large runs are startup checks only. I extracted these files and repeated B. The pressure and face flux files at step 1,200 matched byte for byte.

```sh
node cuts.js inputs -2 > transfer.json
python deck.py runA 1 1200 -2 inputs flow
python deck.py runB 1 1200 -2 inputs total
python deck.py runD 1 2000 -2 inputs tight
python deck.py runC 2 1200 -2 inputs total
python deck.py runI 1 1600 10 inputs export
python deck.py runJ 1 2400 10 inputs backflow
python deck.py runE 1 1600 2 inputs export
python measure.py runA runB runD runC runI runJ runE
python deck.py runH 4 4 -2 inputs total 1.05
python deck.py runG 6 2 -2 inputs total
python measure.py runH runG
python -c 'from deck import make,json; print(make(None,json.load(open("transfer.json")),9,0,count=True))'
```

## cuts.js

```js
// Node 22. Original files in one folder, never edited.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto')
const dir=path.resolve(process.argv[2]||'inputs')
const files=['geometry.json','table.json','network.js','evaluate.js','shape.js']
const hashes=Object.fromEntries(files.map(x=>[x,crypto.createHash('sha256').update(fs.readFileSync(path.join(dir,x))).digest('hex')]))
const [g,t,net,ev,s]=files.map(x=>require(path.join(dir,x)))
if(hashes['geometry.json']!==t.geometry || hashes['table.json']!=='31c16c172a2db4dc97d92e25e07099ef7bd2fbe37891b55fc16f182e30aa3bbf') throw Error('inputs changed')
const mask=Number(process.argv[3]||-2), K=.6, rho=427.3039524949241, f=.015, R=g.r[0]+10, n=g.count[0], pitch=2*Math.PI*R/n
const a=ev(g,t,mask,0,K,true,12),law=ev.cache.curves['0_true'].law
const b=net(g,mask,1,K,{sub:12,law})
if(!a.valid || JSON.stringify(a.arcFlow)!==JSON.stringify(b.arcFlow) || a.feeds[1]<=0)throw Error('mask unavailable')
const q=a.mouthShares.map(x=>x*g.mass/n),arc=a.arcFlow,tip=a.feeds.slice(0,2),parent=tip[0]+tip[1]
const mod=i=>(i+n)%n,area=d=>Math.PI*d*d/4
function dp(m,A,k){return k*m*Math.abs(m)/(2*rho*1e5*(A*1e-6)**2)}
const slot=q.map(m=>dp(m,g.slot*pitch,1)),ring=arc.map(m=>dp(m,area(g.ring),f*pitch/g.ring))
const P=q.map((m,i)=>g.supply-a.loss+law(a.mouthShares[i]).p+slot[i])
const err=Math.max(...P.map((p,i)=>Math.abs(p-P[(i+1)%n]-ring[i])))
if(err>1e-8)throw Error('ring inconsistency')
const idx=Array.from({length:24},(_,i)=>mod(i-6)),cuts=[377,17].map((i,j)=>({arc:i,pBar:P[i]-.5*ring[i],kgIn:arc[i]*(1-2*j)}))
const mouths=idx.map(i=>({id:i,kgOut:q[i],pBar:P[i]-slot[i]}))
const tree=s.tree(g).filter(e=>[16,32,33].includes(e.id))
function length(points){return points.slice(1).reduce((l,p,i)=>l+Math.hypot(...p.map((v,j)=>v-points[i][j])),0)}
const stub=tree[0].points.slice(-5)
const stubBar=dp(parent,area(g.tree[4]),f*length(stub)/g.tree[4])
const twigBar=tip.map((m,j)=>dp(m,area(g.tree[5]),f*length(tree[j+1].points)/g.tree[5]+K+1))
const parentBar=P[12]+twigBar[1]+stubBar
const out=mouths.reduce((v,m)=>v+m.kgOut,0)
const work={parent:stubBar*parent,twigs:twigBar.reduce((v,p,j)=>v+p*tip[j],0),
 ring:idx.reduce((v,i)=>v+ring[i]*arc[i]*(i===17?.5:1),.5*ring[377]*arc[377]),
 slot:idx.reduce((v,i)=>v+slot[i]*q[i],0)}
const lossBar=Object.values(work).reduce((x,y)=>x+y)/out
const byP=(parent*parentBar+cuts.reduce((v,x)=>v+x.kgIn*x.pBar,0)-mouths.reduce((v,x)=>v+x.kgOut*x.pBar,0))/out
if(Math.abs(lossBar-byP)>1e-8 || Math.abs(out-parent-cuts[0].kgIn-cuts[1].kgIn)>1e-10)throw Error('transfer')
console.log(JSON.stringify({mask,hashes,rho,n,pitch,R,g,network:{mass:a.mass,loss:a.loss,residual:a.residual,pResidual:a.pressureResidual,err,iterations:a.iterations},cuts,tip,parent,parentBar,stubBar,twigBar,mouths,out,work,lossBar,byP,paths:[stub,tree[1].points,tree[2].points]},null,2))
```

## deck.py

```python
"""Generate a connected sector directly as OpenFOAM ASCII polyMesh."""
import sys,json,subprocess,math,time,resource
from pathlib import Path
import numpy as np

def make(c,d,m,steps,mode='flow',probes=False,count=False,scale=1):
    assert mode in ('flow','total','tight','export','backflow')
    g=d['g']; rho=d['rho']; R=d['R']; pitch=d['pitch']
    def write(key,txt,cls='dictionary',obj=None):
        f=c/key
        f.parent.mkdir(exist_ok=True,parents=True)
        f.write_text('FoamFile\n{ version 2.0; format ascii; class '+cls+'; object '+(obj or f.name)+'; }\n'+txt+'\n')
    # Local coordinates r, theta increasing with site number, z. Rotate fork to zero.
    def profile(z,key):
        return np.interp(z,g['z'][::-1],g[key][::-1])
    start=-d['paths'][0][0][1]
    slot0=g['lip']-g['slot']/2
    z0=slot0-6
    cap=438
    def subdiv(xs,ns):
        return np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b,n in zip(xs,xs[1:],ns)]+[np.array([xs[-1]])])
    zs=[start,g['fork'][-1],cap,z0,slot0,g['lip'],slot0+g['slot'],460]
    zz=subdiv(zs,[max(1,round((b-a)*m*scale/1.4)) for a,b in zip(zs,zs[1:])])
    # At each pitch keep the groove centered. Gap split across the two sector cuts.
    w=g['width']/(profile(z0,'r')+g['wall']+profile(z0,'depth')/2)*R
    gap=max(1,round(.8*m))
    local=subdiv([-pitch/2,-w/2,w/2,pitch/2],[gap,m,gap])
    a=np.r_[np.concatenate([local[:-1]+pitch*j for j in range(-12,12)]),11.5*pitch]/R
    z=(zz[1:]+zz[:-1])*.5
    th=(a[1:]+a[:-1])*.5
    def radial(zz):
        depth=profile(zz,'depth')
        off=np.r_[np.linspace(0,1,2*m+1)[:,None]*depth,
                  depth+np.arange(1,18*m+1)[:,None]*1.4/m]
        return profile(zz,'r')+g['wall']+off
    rr=radial(zz)
    r=(rr[1:,1:]+rr[:-1,:-1])*.5
    r=r[:,None,:]; z=z[None,None,:]; th=th[None,:,None]
    I,J,L=np.ogrid[:len(r),:th.size,:z.size]
    # Midpoint mask. Plane sections normal to z on curved legs approximate swept bores.
    ring=(r-R)**2+(z-g['lip'])**2<(g['ring']/2)**2
    slot=(z>=slot0)&(z<slot0+g['slot'])&(r<R)
    groove=(I<2*m)&(z>=z0)&(z<slot0)&(abs((J%(2*gap+m))+.5-(2*gap+m)/2)<m/2)
    keep=ring|slot|groove
    for e,pts in enumerate(d['paths']):
        x,y,h=np.array(pts).T
        rad=np.interp(z,-y,np.hypot(x,h))
        angle=np.interp(z,-y,np.arctan2(x,h)+15*math.pi/16)
        end=cap if e and d['tip'][e-1]==0 else -y[-1]
        keep |= (z>=-y[0])&(z<end)&((r-rad)**2+4*r*rad*np.sin(.5*(th-angle))**2<(g['tree'][4 if not e else 5]/2)**2)
    # Retain at least one solid row between the approach and the grooves.
    keep &= (z>=slot0)|(I>=2*m+max(1,round(.5*m)))|groove
    if count:return int(keep.sum())
    shape=tuple(n+1 for n in keep.shape)
    def ids(i,j,k):
        return ((i*shape[1]+j)*shape[2]+k).astype('i')
    vox=np.full(keep.shape,-1,dtype='i')
    N=int(keep.sum()); vox[keep]=np.arange(N)
    i,j,k=[v.astype('i') for v in np.nonzero(keep)]
    # Sample the static pressure in one pitch of the circular ring at each site.
    # Approximate each cell volume by radius times dTheta times dr times dz.
    if probes:
        ringcells=ring[i,0,k]
        weights=r[i,0,k]*np.diff(a)[j]*np.diff(zz)[k]*(rr[i+1,k]+rr[i+1,k+1]-rr[i,k]-rr[i,k+1])/2
        centers=None
        if m<=2:
            center=r[i,0,k]
            ang=th[0,j,0]
            centers=np.column_stack([center*np.cos(ang),center*np.sin(ang),z[0,0,k]])*.001
        return (j//(2*gap+m))[ringcells],weights[ringcells],ringcells,centers
    base=ids(i,j,k)
    u,v,wz=shape[1]*shape[2],shape[2],1
    corners=np.array([0,u,u+v,v,wz,wz+u,wz+u+v,wz+v],dtype='i')
    used=np.zeros(math.prod(shape),bool)
    for x in corners: used[base+x]=True
    lut=used.cumsum(dtype='i')-1
    ii,jj,kk=np.unravel_index(np.flatnonzero(used),shape)
    points=np.column_stack([rr[ii,kk]*np.cos(a[jj]),rr[ii,kk]*np.sin(a[jj]),zz[kk]])*.001
    names=['feed','left','right']+['out'+str(h) for h in range(24)]+['walls']
    patches={n:[] for n in names}
    inside=[]
    padded=np.pad(vox,1,constant_values=-1)
    for axis,face in enumerate([[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2],[0,3,2,1],[4,5,6,7]]):
        step=np.ones(3,dtype='i'); step[axis//2]+=2*(axis%2)-1
        adj=padded[i+step[0],j+step[1],k+step[2]]
        if axis%2:
            o=np.flatnonzero(adj>=0).astype('i')
            inside.append(np.column_stack((o,adj[o],lut[base[o,None]+corners[face]])))
        b=np.flatnonzero(adj<0).astype('i')
        label=np.full(len(b),27)
        if axis==4:
            label[k[b]==0]=0
            mouth=(zz[k[b]]==z0)&(i[b]<2*m)
            label[mouth]=3+j[b[mouth]]//(2*gap+m)
        if axis==2: label[j[b]==0]=1
        if axis==3: label[j[b]==keep.shape[1]-1]=2
        for x in np.unique(label):
            B=b[label==x]
            patches[names[x]].append(np.column_stack((B,lut[base[B,None]+corners[face]])))
    internal=np.concatenate(inside); del inside
    internal=internal[np.lexsort((internal[:,1],internal[:,0]))]
    def mesh(obj,cls,x):
        fmt={'points':'(%.13g %.13g %.13g)','faces':'4(%d %d %d %d)'}.get(obj,'%d')
        name='constant/polyMesh/'+obj
        write(name,str(len(x))+'\n(',cls)
        with (c/name).open('a') as out:
            for j0 in range(0,len(x),50000):
                out.write('\n'.join(fmt%tuple(row) for row in x[j0:j0+50000])+'\n')
            out.write(')\n')
    mesh('points','vectorField',points)
    nf=len(internal); desc=[]; owner=[internal[:,0]]; faces=[internal[:,2:]]; areas={}
    for name,items in patches.items():
        p=np.concatenate(items); kind='wall' if name=='walls' else 'patch'
        desc.append(f'{name} {{ type {kind}; nFaces {len(p)}; startFace {nf}; }}')
        owner.append(p[:,0]); faces.append(p[:,1:]); nf+=len(p)
        if name!='walls':
            A,B,C,D=points[p[:,1:]].transpose(1,0,2)
            areas[name]=np.linalg.norm(np.cross(C-A,D-B),axis=1).sum()/2
    mesh('faces','faceList',np.concatenate(faces))
    mesh('owner','labelList',np.concatenate(owner)[:,None])
    mesh('neighbour','labelList',internal[:,1:2])
    write('constant/polyMesh/boundary',str(len(names))+'\n(\n'+'\n'.join(desc)+'\n)','polyBoundaryMesh')
    assert all(len(patches['out'+str(h)])==1 and len(patches['out'+str(h)][0])==2*m*m for h in range(24))
    (c/'areas.json').write_text(json.dumps(areas))
    print('cells',N,'open areas',areas['feed'],areas['left'],areas['out0'],flush=True)
    write('system/controlDict',f"""application simpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {steps}; deltaT 1;
writeControl timeStep; writeInterval {max(1,steps//4)}; writePrecision 12;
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
relaxationFactors { fields { p 0.25; } equations { U 0.62; k 0.65; omega 0.65; } }""")
    if mode in ('tight','export','backflow'):
        fv=c/'system/fvSolution'
        fv.write_text(fv.read_text().replace('relTol 0.01;', 'relTol 0.0001;').replace('U 0.62;', 'U 0.48;').replace('p 0.25;', 'p 0.18;'))
    write('constant/transportProperties','transportModel Newtonian; nu [0 2 -1 0 0 0 0] 2.7112939274941096e-7;')
    write('constant/turbulenceProperties','simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }')
    def field(key,dims,val,wall,bc):
        body='dimensions ['+dims+' 0 0 0 0];\ninternalField uniform '+val+';\nboundaryField\n{\n'
        body+='walls { type '+wall+'; }\n'
        for name in names[:-1]:
            body+=name+' { type '+bc(name)+'; }\n'
        write('0/'+key,body+'}', 'volVectorField' if key=='U' else 'volScalarField')
    def pbc(n):
        if n in ('left','right'):
            v=(d['cuts'][int(n=='right')]['pBar']-d['cuts'][0]['pBar'])*1e5/rho
            if mode=='backflow':return f'totalPressure; p0 uniform {v}; value uniform {v}'
            if mode in ('total','tight'):
                v+=.5*(d['cuts'][int(n=='right')]['kgIn']/rho/(math.pi*(g['ring']*.001)**2/4))**2
                return f'totalPressure; p0 uniform {v}; value uniform {v}'
            return f'fixedValue; value uniform {v}'
        return 'zeroGradient'
    def ubc(n):
        if n=='feed':return f"fixedValue; value uniform (0 0 {d['parent']/rho/areas[n]})"
        if n.startswith('out'):
            q=d['mouths'][int(n[3:])]['kgOut']/rho
            return f'flowRateOutletVelocity; volumetricFlowRate constant {q}; value uniform (0 0 -{q/areas[n]})'
        return ('pressureInletOutletVelocity' if mode!='flow' else 'pressureInletUniformVelocity')+'; value uniform (0 0 0)'
    field('p','0 2 -2','0','zeroGradient',pbc)
    field('U','0 1 -1','(0 0 0)','noSlip',ubc)
    for key,dims,val,wall in [('k','0 2 -2','0.06','kqRWallFunction'),('omega','0 0 -1','450','omegaWallFunction'),('nut','0 2 -1','0','nutkWallFunction')]:
        fix='value uniform '+val
        field(key,dims,val,wall+'; '+fix,lambda n:'calculated; '+fix if key=='nut' else ('zeroGradient' if n.startswith('out') else 'inletOutlet; inletValue uniform '+val+'; '+fix))
if __name__=='__main__':
    c=Path(sys.argv[1]); c.mkdir()
    m,steps,mask=map(int,sys.argv[2:5])
    data=subprocess.check_output(['node',str(Path(__file__).with_name('cuts.js')),sys.argv[5] if len(sys.argv)>5 else 'inputs',str(mask)])
    (c/'transfer.json').write_bytes(data)
    scale=float(sys.argv[7]) if len(sys.argv)>7 else 1
    (c/'scale').write_text(str(scale))
    make(c,json.loads(data),m,steps,*sys.argv[6:7],scale=scale)
    for tool in ['checkMesh','simpleFoam']:
        t=time.monotonic()
        with (c/('log.'+tool)).open('w') as out:
            res=subprocess.run([tool,'-case',str(c)],stdout=out,stderr=subprocess.STDOUT)
        print(tool,res.returncode,time.monotonic()-t,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,flush=True)
        log=(c/('log.'+tool)).read_text()
        if res.returncode or (tool=='checkMesh' and 'Mesh OK.' not in log):raise RuntimeError(log[-1600:])
```

## measure.py

```python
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
```
