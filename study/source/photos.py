"""Original path traced views of the supplied Engine Teams geometry and an illustrative groove. All photometric choices are artistic."""
import ctypes, os, glob, importlib.util, hashlib
from pathlib import Path
# A sandbox may have LLVM installed outside the default search path.
llvm=sorted(glob.glob('/nix/store/*llvm*/lib/libLLVM.so'))
if llvm: os.environ.setdefault('DRJIT_LIBLLVM_PATH',llvm[0])
import mitsuba as mi, drjit as dr
mi.set_variant('llvm_ad_rgb')
dr.set_thread_count(3)
import numpy as np, json, time, math, argparse
from PIL import Image, PngImagePlugin
from scipy.ndimage import gaussian_filter
S=mi.ScalarTransform4f
def rgb(x):return dict(type='rgb',value=x)
def conductor(r,metal):
    desc=dict(type='roughconductor',distribution='ggx',alpha=r)
    if metal=='Cu':desc['material']='Cu'
    else:
        val=np.array(metal)
        desc.update(eta=rgb([2.,2.,2.]),k=rgb(np.sqrt((9*val-1)/(1-val)).tolist()))
    return desc
def mesh(name,x,f,shader,finish=None,bump=False,flat=False):
    pts,inv=np.unique(f,return_inverse=True)
    x=np.ascontiguousarray(x[pts],np.float32)
    f=inv.reshape(-1,3).astype(np.uint32)
    if bump:
        # Micro scratches and patchiness in common cylindrical coordinates.
        rng=np.random.default_rng(2216)
        n=1536
        dots=rng.normal(size=(n,n)).astype("f")
        z=gaussian_filter(dots,sigma=(.72,3.9))
        z2=gaussian_filter(dots,sigma=(5.,.85))
        h=np.clip(.5+.10*dots+.088*z/z.std()+.15*z2/z2.std(),0,1)
        for i in range(465):
            row,col=rng.integers(0,n-45,size=2)
            l=rng.integers(1,43)
            h[row,col:col+l]*=.21
        shader={'type':'bumpmap','texture':{'type':'bitmap','bitmap':mi.Bitmap(h.astype('f')),'raw':True,'wrap_mode':'repeat'},'bsdf':shader,'scale':.00010}
    props=mi.Properties()
    props['bsdf']=mi.load_dict(shader)
    obj=mi.Mesh(name,len(x),len(f),props,has_vertex_normals=not flat,has_vertex_texcoords=bump)
    par=mi.traverse(obj)
    par['vertex_positions']=x.ravel()
    par['faces']=f.ravel()
    if bump:
        uv=np.stack([np.mod(np.arctan2(x[:,1],x[:,0]),2*np.pi)/(2*np.pi),x[:,2]],axis=1)
        par['vertex_texcoords']=uv.ravel()
    par.update()
    if finish is not None:
        obj.add_attribute("vertex_rough",1,finish[pts].astype('f'))
    if not flat:obj.recompute_vertex_normals()
    obj.initialize()
    if name=='CastDetail':
        # Use the azimuthal envelope to remove axial streaks from triangulation.
        from scipy.ndimage import gaussian_filter1d
        p=mi.traverse(obj)
        ns=np.array(p['vertex_normals']).reshape(-1,3)
        height=-x[:,2]*1000
        rad=np.maximum(np.hypot(x[:,0],x[:,1]),.001)*1000
        bins=np.arange(33,436,3)
        profile=gaussian_filter1d([np.percentile(rad[np.abs(height-h)<6],20) for h in bins],2.)
        radial=np.c_[x[:,:2]*1000/rad[:,None],np.interp(height,bins,np.gradient(profile,3))]
        radial/=np.linalg.norm(radial,axis=1)[:,None]
        w=np.clip((5-(rad-np.interp(height,bins,profile)))/4,0,1)
        w*=(height>45)&(height<429)&((ns*radial).sum(1)>.40)
        ns=ns*(1-.91*w[:,None])+.91*w[:,None]*radial
        ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1.e-5)
        p['vertex_normals']=ns.astype('f').ravel()
        p.update()
    return obj
def scene(eye,target,up,fov,w,h,focus=None,side=False):
    camera=dict(type='perspective',fov=fov,fov_axis='y',to_world=S.look_at(origin=eye,target=target,up=up),
       sampler=dict(type='independent',sample_count=4),
       film=dict(type='hdrfilm',width=w,height=h,pixel_format='rgb',rfilter=dict(type='gaussian')))
    if focus:camera.update(type='thinlens',focus_distance=focus[0],aperture_radius=focus[1])
    sc=dict(type='scene',sensor=camera,integrator=dict(type='path',max_depth=7,rr_depth=4),sky=dict(type='constant',radiance=rgb([.005,.007,.010])))
    def lamp(pos,x,y,col):
        shape=dict(type='rectangle',to_world=S.look_at(origin=pos,target=[0.,0.,0.],up=[0.,0.,1.])@S.scale([x/2,y/2,1.]),
            emitter={'type':'area','radiance':rgb(col)})
        sc['lamp_%d'%len(sc)]=shape
    if side:
        lamp([-1.72,.58,.41],.24,1.92,[7.2,7.25,7.35])
        lamp([1.65,-.82,.75],.67,1.37,[3.65,3.61,3.35])
        lamp([-.48,-1.47,1.35],.96,.33,[2.1,2.05,1.94])
        lamp([.34,.32,1.47],1.17,.36,[4.6,4.45,4.21])
        lamp([.01,-1.79,-.6],.23,.22,[2.75,2.2,1.5])
        lamp([-1.55,-.41,-.56],.63,.91,[1.17,1.05,.92])
        lamp([.24,-.26,-1.55],.78,.89,[1.05,.86,.69])
    else:
        lamp([-1.2,-.93,.77],.94,1.85,[5.5,5.2,4.8])
        lamp([1.66,.66,.35],.46,1.7,[5.8,7.2,9.3])
        lamp([1.6,-.56,-.2],.46,1.52,[.79,.78,.77])
        lamp([-.8,.35,-.83],.19,1.44,[6.9,3.5,1.9])
        lamp([.04,.1,1.62],1.2,.66,[1.7,1.9,2.3])
        lamp([.75,-1.2,.48],.82,.19,[1.6,2.1,2.8])
        lamp([-.88,-1.6,.05],.115,1.55,[4.65,4.95,5.18])
    return sc
def broken_edges(sc,bell):
    # Only the 62 synthetic severed tips change. Preserve the embedded shell.
    points=bell['xyz'][-62*140:].reshape(62,140,3).mean(1)
    if not np.allclose(-points[:,2],np.tile([368,438],31),atol=.15):
        raise ValueError("Unexpected shape for reconstructed terminal edges")
    verts=[]; faces=[]; groups=[]
    n=56
    for i,(x,y,z) in enumerate(points):
        th=math.atan2(y,x)
        u=np.arange(n)*math.tau/n
        sign=1 if z>-400 else -1
        # Mean offset, cut tilt and small edge chips are artistic assumptions.
        free=6.4+1.75*np.cos(7*i+.2)
        chipped=.31*np.sin(13*u+2*i)+.23*np.cos(7*u+5*i)+.13*np.sin(21*u+i)
        slope=(.43+.13*np.cos(i*2))*np.cos(u-th+.27*np.cos(3*i))
        strips=[(5.8,6.6,0,2),(5.8,1.4-free,1,2),(6.1,.16-free,1,1),
                (6.5,-.05-free,1,0),(8.8,-.05-free,1,0),(9.4,.42-free,1,0),
                (9.45,1.8-free,1,1),(8.7,2.2-free,1,2),(8.6,2.9-free,1,2),
                (8.9,3.3-free,1,1),(8.85,6.6,0,1)]
        start=len(verts)*n
        for j,(r,h,c,gid) in enumerate(strips):
            a=r+.10*chipped
            v=np.stack([x+a*np.cos(u),y+a*np.sin(u),z+sign*(h+c*(r*slope+chipped))],1)
            verts.append(v)
            if j:
                k=start+(j-1)*n+np.arange(n)
                l=start+(j-1)*n+(np.arange(n)+1)%n
                f=np.vstack([np.stack([k,l,l+n],1),np.stack([k,l+n,k+n],1)])
                faces.append(f if sign>0 else f[:,::-1])
                groups.extend([strips[j-1][-1]]*(2*n))
    xyz=np.vstack(verts)*.001
    ff=np.vstack(faces)
    rough=conductor(.16,[.78,.76,.71])
    bright=dict(type='blendbsdf',weight=.38,metal=rough,oxide=dict(type='diffuse',reflectance=rgb([.65,.61,.52])))
    for i,m in enumerate([bright,conductor(.098,[.62,.6,.57]),conductor(.28,[.19,.175,.145])]):
        sc['fracture%d'%i]=mesh('Section%d'%i,xyz,ff[np.array(groups)==i],m,flat=i==0)

def whole(args):
    g=np.load(args.model)
    x=g['xyz']/1000; f=g['tri']; material=g['mat']; parts=g['part']
    if args.bell:
        bell=np.load(args.bell)
        if args.fractures:
            bell=dict(bell)
            drop=62*280
            bell['tri']=bell['tri'][:-drop]
            bell['mat']=bell['mat'][:-drop]
        stay=(parts!=2216)&(parts!=2217)
        f=np.vstack([f[stay],bell['tri']+len(x)])
        x=np.vstack([x,bell['xyz']/1000])
        material=np.r_[material[stay],bell['mat']]
    camera=np.array([math.sin(args.angle),-math.cos(args.angle),args.rise])*2.6
    if args.side:
        sc=scene(camera,[0.,0.,.029],[0.,0.,1.],25.7,args.width,args.height,(2.49,.007),side=True)
    else:
        sc=scene(camera,[0.,0.,.008],[0.,0.,1.],23.6,args.width,args.height)
    if args.fractures: broken_edges(sc,bell)
    cats=np.where(material==0,0,np.where(material==52,1,np.where(material==3,2,3)))
    z=x[:,2]*1000
    phi=np.arctan2(x[:,1],x[:,0])
    radius=np.hypot(x[:,0],x[:,1])*1000
    # Estimate the cast envelope from the embedded shell for optical finish only.
    h=np.arange(-468,-32,4)
    si=np.unique(f[cats==1].ravel())
    edge=np.array([np.quantile(radius[si[np.abs(z[si]-level)<5]],.16) for level in h])
    branch=np.clip((radius-np.interp(z,h,edge)-5.)/8,0,1)
    if args.side:
        nickel=np.where(z<-35,.48-.245*branch,.22+.06*np.sin(7*phi))
        nickel=np.where(z<-435,.095+.035*np.sin(250*phi+.25*z),nickel)
    else:
        nickel=np.where(z<-35,.45-.3*branch,.22+.06*np.sin(7*phi))
        nickel=np.where(z<-435,.12+.035*np.sin(250*phi+.25*z),nickel)
    if args.fractures:
        flank=np.clip((radius-np.interp(z,h,edge)-3.0)/7.5,0.,1.)
        nickel=np.where((z<-45)&(z>-430),.46-.342*flank,nickel)
    nickel=np.where(z<-464,.08,nickel)
    rubbed=.027*(np.sin(z*.29+4*np.cos(phi*16))+.65*np.sin(43*phi+.56*z)+.2*np.cos(6*z))
    thin=np.where(np.sin(.61*z+3*phi)>0,.115,.18)
    other=np.where(z<-440,.115,np.where(z>250,.24,.35))
    for i,(finish,metal) in enumerate([(.225,'Cu'),(nickel,[.70,.64,.56]),(thin,[.58,.56,.52]),(other,[.41,.405,.40])]):
        alpha=np.clip(finish+rubbed,.05,.56)
        tint=conductor({'type':'mesh_attribute','name':'vertex_rough'},metal)
        if args.side and i==1:
            tint=dict(type="blendbsdf",weight=.155,metal=tint,oxide=dict(type="diffuse",reflectance=rgb([.3,.285,.261])))
        sc['asset_%d'%i]=mesh('CastDetail' if args.fractures and i==1 else 'Parent%d'%i,x,f[cats==i],tint,alpha,bump=args.side and i==1,flat=args.side and i==2)
    return sc
def macro(args):
    g=json.loads(Path(__file__).with_name("geometry.json").read_text())
    j=g["z"].index(0)
    w,d=g["width"],g["depth"][j]
    pitch=math.tau*g["r"][j]/g["count"][j]
    # mm on a developed section. A small optical edge radius is illustrative.
    ds=.0058
    curve=[(-pitch+w/2,-d),(-pitch+w/2,0),(-w/2,0),(-w/2,-d),(w/2,-d),(w/2,0),(pitch-w/2,0),(pitch-w/2,-d)]
    def segment(a,b):
        n=math.ceil(np.linalg.norm(np.subtract(b,a))/ds)
        return np.linspace(a,b,n,endpoint=False)
    shape=np.vstack([segment(p,q) for p,q in zip(curve,curve[1:])])
    shape=gaussian_filter(shape,(4.0,0),mode="nearest")
    nx,nz=np.gradient(shape,axis=0).T
    norm=np.hypot(nx,nz)
    nx,nz=-nz/norm,nx/norm
    rows=int(8.8/ds)
    cols=len(shape)
    Y=np.linspace(-3.3,5.5,rows)
    rng=np.random.default_rng(1973)
    noise=rng.normal(size=(rows,cols)).astype('f')
    # Scattered crowns, lithography-free synthetic topography. Heights from 0 to 50 microns.
    def field(sig):
        n=gaussian_filter(noise,sig)
        return (n-n.mean())/n.std()
    pads=field(3.35)
    bump=.008*np.tanh(.5*pads+.32*field(14))+.00065*field(1)+.00025*noise
    bump+=.004*np.sqrt(np.maximum(0,1-((pads-1.8)/.85)**2))
    Z=np.clip((bump+.014),0,.05)
    xyz=np.empty((rows,cols,3),dtype='f')
    xyz[:,:,0]=shape[:,0]+Z*nx
    xyz[:,:,1]=Y[:,None]
    xyz[:,:,2]=shape[:,1]+Z*nz
    xyz=xyz.reshape(-1,3)*.238
    ix=(np.arange(rows-1)[:,None]*cols+np.arange(cols-1)).ravel().astype('i')
    tri=np.vstack([np.stack([ix,ix+1,ix+cols+1],1),np.stack([ix,ix+cols+1,ix+cols],1)])
    target=np.array([-.071,0.,-.022])
    eye=np.array([.237,-.84,1.12])
    sc=scene(eye,target,[-.195,.47,.93],16.8,args.width,args.height,(np.linalg.norm(eye-target)+.02,.014),side=args.side)
    # Illustrative rounded grain crowns fused into the wall, all within 0.050 mm.
    from scipy.spatial import ConvexHull
    uv=rng.normal(size=(134,3))
    uv=uv/np.linalg.norm(uv,axis=1)[:,None]
    hull=ConvexHull(uv)
    faces=hull.simplices
    a,b,c=uv[faces].transpose(1,0,2)
    reverse=np.sum(np.cross(b-a,c-a)*a,axis=1)<0
    faces[reverse]=faces[reverse,::-1]
    grains=4900
    xx=rng.integers(0,cols,size=grains)
    yy=rng.integers(0,rows,size=grains)
    normals=np.column_stack([nx[xx],0.*yy,nz[xx]])
    radius=rng.uniform(.009,.025,size=grains)
    oz=np.minimum(Z[yy,xx]+rng.uniform(-.2,.12,size=grains)*radius,.05-radius*1.05)
    center=np.column_stack([shape[xx,0],Y[yy],shape[xx,1]])+oz[:,None]*normals
    spheres=center[:,None,:]+radius[:,None,None]*uv[None,:,:]*rng.uniform(.87,1.05,size=(grains,1,3))
    facets=faces[None,:,:]+len(uv)*np.arange(grains)[:,None,None]
    sc['beads']=mesh('Crowns',spheres.reshape(-1,3)*.238,facets.reshape(-1,3),conductor(.165,'Cu'))
    sc["groove"]=mesh("Grain",xyz,tri,dict(type="blendbsdf",weight=.18,metal=conductor(.264,"Cu"),oxide=dict(type="diffuse",reflectance=rgb([.42,.135,.059]))))
    return sc

def render(args):
    sc=whole(args) if not args.macro else macro(args)
    start=time.time()
    obj=mi.load_dict(sc)
    print('scene',time.time()-start,flush=True)
    if not args.batch:
        color=np.array(mi.render(obj,seed=4242,spp=args.samples))
        save(args,color,args.samples)
    else:
        # Preserve partial estimates while tracing a long exposure.
        total=None
        for i in range(0,args.samples,args.batch):
            n=min(args.samples-i,args.batch)
            rays=np.array(mi.render(obj,seed=4242+i,spp=n))
            total=rays*n if total is None else total+rays*n
            save(args,total/(i+n),i+n)
            print(i+n, "samples after", time.time()-start,flush=True)
    print('render',time.time()-start,flush=True)
def save(args,color,samples):
    # Compress specular peaks then apply display gamma
    color=np.maximum(0,color*args.exposure)
    color=np.clip(color*(2.51*color+.03)/(color*(2.43*color+.59)+.14),0,1)
    color=np.where(color<.0031308,12.92*color,1.055*np.maximum(color,0)**(1/2.4)-.055)
    # The Linux wheel distributes a versioned TBB without the unversioned link.
    library=Path(importlib.util.find_spec('oidn').origin).parent/'lib.linux.x64'/'libtbb.so.12.5'
    if library.exists(): ctypes.CDLL(str(library),mode=ctypes.RTLD_GLOBAL)
    import oidn
    dev=oidn.NewDevice()
    oidn.CommitDevice(dev)
    flt=oidn.NewFilter(dev,"RT")
    color=np.ascontiguousarray(color,np.float32)
    clean=np.empty_like(color)
    for k,v in (("color",color),("output",clean)):
        oidn.SetSharedFilterImage(flt,k,v,oidn.FORMAT_FLOAT3,args.width,args.height)
    oidn.CommitFilter(flt)
    oidn.ExecuteFilter(flt)
    assert oidn.GetDeviceError(dev)==0
    oidn.ReleaseFilter(flt)
    oidn.ReleaseDevice(dev)
    color=np.clip(.97*clean+.03*color,0,1)
    info=PngImagePlugin.PngInfo()
    info.add_text("Description","Path traced illustration of " + ("a synthetic copper surface" if args.macro else "the Engine Teams mesh"))
    sources=[Path(__file__).with_name("geometry.json")]
    if not args.macro:
        sources.append(Path(args.model))
        if args.bell:sources.append(Path(args.bell))
    for path in sources:info.add_text(path.name+" SHA256",hashlib.sha256(path.read_bytes()).hexdigest())
    info.add_text("Samples per pixel",str(samples))
    dst=Path(args.output)
    tmp=dst.with_suffix('.tmp.png')
    Image.fromarray(np.around(255*color).astype('uint8')).save(tmp,pnginfo=info)
    tmp.replace(dst)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--model',default='review/engine.npz')
    p.add_argument('--bell',help='Optional replacement for original bell parts 2216 and 2217')
    p.add_argument('--macro',action='store_true')
    p.add_argument('--output',default='review/photo.png')
    p.add_argument('--batch',default=0,type=int)
    p.add_argument('--samples',default=8,type=int)
    p.add_argument('--width',default=484,type=int)
    p.add_argument('--height',default=620,type=int)
    p.add_argument('--fractures',action='store_true')
    p.add_argument('--side',action='store_true')
    p.add_argument('--rise',type=float)
    p.add_argument('--angle',type=float)
    p.add_argument('--exposure',type=float)
    args=p.parse_args()
    if args.rise is None: args.rise=-.31 if args.side else -.42
    if args.angle is None: args.angle=-.677 if args.side else -.262
    if args.exposure is None: args.exposure=1.21 if args.side else .77
    render(args)
