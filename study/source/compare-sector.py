"""Compare the exported inner contour with the parent public triangles.
Usage: python compare-sector.py [engine.npz] or python compare-sector.py to load via parent.py
"""
import hashlib,json,sys,math
from pathlib import Path
import numpy as np
import solid

root=Path(__file__).resolve().parent.parent

def probe(T,z,theta):
    # Intersect all triangles spanning the plane with a positive radial half-line.
    T=T[(T[:,:,2].min(1)<z)&(T[:,:,2].max(1)>=z)]
    c,s=math.cos(theta),math.sin(theta)
    X=T[:,:,0]*c+T[:,:,1]*s
    Y=-T[:,:,0]*s+T[:,:,1]*c
    Z=T[:,:,2]-z
    a,b,d=[Y[:,i]*Z[:,j]-Z[:,i]*Y[:,j] for i,j in ((1,2),(2,0),(0,1))]
    W=np.column_stack((a,b,d))
    W=W[abs(W.sum(1))>1e-13]
    X=X[abs(a+b+d)>1e-13]
    B=W/W.sum(1)[:,None]
    radii=(X*B).sum(1)
    ok=(radii>0)&(B.min(1)>=-1e-9)
    if not np.any(ok): raise ValueError('no radial intersection')
    return float(radii[ok].min())

def fit_contour(original,base,source_hash):
    """Use a disjoint azimuth band. Keep the parent's own endpoint extent."""
    azis=np.arange(25.37,335,15)
    zs=sorted(set(range(-228,469,4)).union([470,450,386,314,236,155,146,70,38,-38,-95,-210,-229.99]),reverse=True)
    groups=[original['xyz'][original['tri'][original['part']==k]].astype('f8') for k in range(4)]
    radii=[]; minimum=[]; maximum=[]; hits=[]
    for z in zs:
        triangles=groups[0 if z>200 else 1 if z>70 else 2 if z>=-40 else 3]
        # The lower liner starts about 0.1 mm beyond 200 due to mesh quantisation.
        # Use the upper liner just inside its lower cap at 200 and 70 mm.
        intercept=-z+1e-5 if z in (200,70) else -z
        T=triangles[(triangles[:,:,2].min(1)<intercept)&(triangles[:,:,2].max(1)>=intercept)]
        if not len(T): raise ValueError('No copper at '+str(z))
        points=[probe(T,intercept,math.radians(theta)) for theta in azis]
        hits.append(points)
        radii.append(float(np.median(points)))
        minimum.append(min(points)); maximum.append(max(points))
    raw=dict(unit="mm",z=zs,r=radii)
    canonical=lambda g:json.dumps(g,sort_keys=True).encode()
    digest=lambda g:hashlib.sha256(canonical(g)).hexdigest()
    source=dict(geometry=digest(raw),source_geometry=source_hash,parent_parts=[0,1,2,3],**raw,
        parent_triangles_sha256=hashlib.sha256(b''.join(t.astype('<f8').tobytes() for t in groups)).hexdigest(),
        description="Inside radius. Median across azimuths. Positive z toward lip. z=200 and 70 sampled 0.00001 mm toward chamber.",
        degrees=azis.tolist(),minimum_mm=minimum,maximum_mm=maximum,rays_mm=hits)
    (root/'contour.json').write_text(json.dumps(source,separators=(',',':'))+'\n')
    i=[k for k,z in enumerate(zs) if abs(z)<=38]
    pitch=base['count'][base['z'].index(0)]
    g=dict(unit='mm',sector_count=6,count=pitch,width=base['width'],wall=base['wall'],
           z=[zs[k] for k in i],r=[radii[k] for k in i],
           depth=np.interp([zs[k] for k in i],base['z'][::-1],base['depth'][::-1]).tolist())
    data=solid.layout(g)
    path=root/'reconstructed.3mf'
    solid.package(path,*solid.surface(*solid.grid(data,1)),geometry=digest(g))
    report=solid.check(path,data)
    v,f=solid.reopen(path)
    from sectors import intersection_count,gauges
    count,hits=intersection_count(v,f)
    solid.require(hits==0,'reconstructed mesh collision')
    report.update(geometry=digest(g),parameters=g,contour_geometry=source['geometry'],source_geometry=source_hash,
                  file=path.name,file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  nonincident_pairs_after_broadphase=count,nonincident_intersections=hits,parameter_comparison=gauges(v,f,data))
    return report,np.array(v)[np.array(f)]

def main():
    if len(sys.argv)>1: original=np.load(sys.argv[1])
    else:
        import parent
        original=parent.read('')[0]
    parent_mesh=original['xyz'][original['tri'][original['part']==2]].astype('f8')
    sha=hashlib.sha256((root/'source'/'geometry.json').read_bytes()).hexdigest()
    path=root/'posted.3mf'
    data=json.loads((root/'solids.json').read_text())
    assert sha==data['geometry'] and data['sectors'][0]['file_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    v,f=solid.reopen(path)
    mesh=np.array(v)[np.array(f)]
    a,b=data['sectors'][0]['z_mm']
    angle=data['sectors'][0]['degrees']
    samples=[]
    for i in range(40):
        z=a+(b-a)*(i+.5)/40
        azi=angle*(((17*i)%40+.5)/40-.5)
        theta=math.radians(azi)
        parent_r=probe(parent_mesh,-z,theta)
        posted_r=probe(mesh,z,theta)
        samples.append(dict(z_mm=z,degrees=azi,parent_mm=parent_r,sector_mm=posted_r,error_mm=posted_r-parent_r))
    errors=[abs(row['error_mm']) for row in samples]
    report=dict(geometry=sha,parent_part=2,parent_triangles_sha256=hashlib.sha256(parent_mesh.astype('<f8').tobytes()).hexdigest(),
                posted_file_sha256=data['sectors'][0]['file_sha256'],quantity='inner radius at first positive radial intersection',
                within_025_mm=sum(e<=.25 for e in errors),mean_absolute_mm=sum(errors)/len(errors),
                worst_mm=max(errors),samples=samples)
    print(report['within_025_mm'],report['mean_absolute_mm'],report['worst_mm'])
    (root/'parent-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    base=json.loads((root/'source'/'geometry.json').read_text())
    fitted,remesh=fit_contour(original,base,sha)
    values=[]
    for sample in samples:
        z=sample['z_mm']
        m=probe(remesh,z,math.radians(sample['degrees']))
        values.append(dict(z_mm=z,degrees=sample['degrees'],parent_mm=sample['parent_mm'],sector_mm=m,error_mm=m-sample['parent_mm']))
    errors=[abs(row['error_mm']) for row in values]
    fitted.update(within_025_mm=sum(e<=.25 for e in errors),mean_absolute_mm=sum(errors)/len(errors),worst_mm=max(errors),samples=values)
    print(fitted['within_025_mm'],fitted['mean_absolute_mm'],fitted['worst_mm'])
    (root/'reconstructed.json').write_text(json.dumps(fitted,indent=2)+'\n')

if __name__=='__main__': main()
