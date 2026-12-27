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
