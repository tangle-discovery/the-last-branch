"""Export and inspect two isolated, open groove sectors in millimetres."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from xml.etree.ElementTree import fromstring
import numpy as np
import solid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def sha(data):
    return hashlib.sha256(data).hexdigest()

def intersection_count(vertices,faces):
    """Separating-axis test for triangle pairs sharing no vertex."""
    surf=np.asarray(vertices)[np.asarray(faces)]
    face=np.asarray(faces)
    lo=surf.min(1)-1e-10
    hi=surf.max(1)+1e-10
    order=np.argsort(lo[:,2])
    end=np.searchsorted(lo[order,2],hi[order,2],side='right')
    pairs=[]
    for j,i in enumerate(order):
        cand=order[j+1:end[j]]
        cand=cand[((lo[cand,:2]<=hi[i,:2]) & (hi[cand,:2]>=lo[i,:2])).all(1)]
        cand=cand[~(face[cand,:,None]==face[i,None,:]).any((1,2))]
        if cand.size:
            pairs.append(np.stack((np.full_like(cand,i),cand),axis=1))
    if not pairs:
        return 0,0
    pairs=np.vstack(pairs)
    hits=0
    for sub in np.array_split(pairs,1+len(pairs)//2000):
        a,b=surf[sub[:,0]],surf[sub[:,1]]
        ea,eb=np.roll(a,1,axis=1)-a,np.roll(b,1,axis=1)-b
        na=np.cross(ea[:,0],ea[:,1])[:,None,:]
        nb=np.cross(eb[:,0],eb[:,1])[:,None,:]
        cross=np.cross(ea[:,:,None],eb[:,None,:]).reshape(-1,9,3)
        # In-plane edge normals handle coplanar cells.
        axes=np.concatenate([na,nb,cross,np.cross(ea,na),np.cross(eb,nb)],axis=1)
        norm=np.linalg.norm(axes,axis=2)
        pa=np.einsum('ijk,ilk->ijl',axes,a)
        pb=np.einsum('ijk,ilk->ijl',axes,b)
        gap=np.maximum(pa.min(2)-pb.max(2),pb.min(2)-pa.max(2))
        separate=(norm>1e-14)&(gap>1e-10*norm)
        hits+=int((~separate.any(1)).sum())
    return int(len(pairs)),hits

def gauges(v,faces,data):
    """Probe 41 axial positions, comparing interpolated mesh sides to parameters."""
    profile,count,shown,_,_=data
    azimuth=(.5-shown/2)*2*np.pi/count
    c,s=np.cos(azimuth),np.sin(azimuth)
    rows=np.array(profile)
    zs=np.linspace(rows[0,0],rows[-1,0],41)
    verts=np.asarray(v)
    radius=np.hypot(verts[:,0],verts[:,1])
    # At each mesh station find the nearest points to the four ideal corners.
    samples=[]
    for z in np.unique(verts[:,2]):
        r,t,d,w=[np.interp(z,rows[:,0],col) for col in rows.T[1:5]]
        pair=[]
        for R in (r+t,r+t+d):
            ids=np.flatnonzero((verts[:,2]==z)&(abs(radius-R)<1e-7))
            for target in (-w/2,w/2):
                tangent=verts[ids,1]*c-verts[ids,0]*s
                point=ids[np.argmin(abs(tangent-target))]
                pair.append(point)
        samples.append(pair)
    edges={tuple(sorted((a,b))) for tri in faces for a,b in zip(tri,(*tri[1:],tri[0]))}
    for i,j in zip(samples,samples[1:]):
        solid.require(all(tuple(sorted(e)) in edges for e in zip(i,j)),'missing axial flank edge')
    sample=verts[np.array(samples)]
    profile_z=sample[:,0,2]
    points=np.array([[np.interp(zs,profile_z,col) for col in side.T] for side in sample.swapaxes(0,1)])
    width_err=max(np.max(abs(np.linalg.norm(points[i]-points[i+1],axis=0)-np.interp(zs,rows[:,0],rows[:,4]))) for i in (0,2))
    depth_err=max(np.max(abs(np.hypot(*points[i+2,:2])-np.hypot(*points[i,:2])-np.interp(zs,rows[:,0],rows[:,3]))) for i in (0,1))
    solid.require(max(width_err,depth_err)<.001,"profile error")
    return dict(stations=len(zs),maximum_width_error_mm=float(width_err),maximum_depth_error_mm=float(depth_err))

def run():
    source=(HERE/'geometry.json').read_bytes()
    parent=json.loads(source)
    obj=json.loads((ROOT/'redrawn.json').read_bytes())
    design=obj['candidate']
    assert obj['source_geometry']==sha(source) and obj['geometry']==sha(json.dumps(design,sort_keys=True).encode())
    checks=dict(geometry=sha(source),sectors=[])
    for name,g,key in [('posted',parent,sha(source)),('redrawn',design,obj['geometry'])]:
        data=solid.layout(dict(g,sector_count=6))
        output=ROOT/(name+'.3mf')
        with TemporaryDirectory(dir=ROOT) as tmp:
            path=Path(tmp)/output.name
            solid.package(path,*solid.surface(*solid.grid(data,2)),geometry=key)
            result=solid.check(path,data)
            with ZipFile(path) as archive:
                xml=fromstring(archive.read(solid.TARGET))
                assert xml.find('{'+solid.CORE+'}metadata').text=='SHA-256 geometry '+key
            v,f=solid.reopen(path)
            count,hits=intersection_count(v,f)
            solid.require(hits==0,'nonincident triangle intersection')
            result.update(geometry=key,file=path.name,file_sha256=sha(path.read_bytes()),
                          nonincident_pairs_after_broadphase=count,nonincident_intersections=hits,
                          parameter_comparison=gauges(v,f,data))
            checks['sectors'].append(result)
            print(json.dumps(result,indent=2),flush=True)
            path.replace(output)
    # Ensure that the collision test actually reports an intentionally crossing pair.
    sample=[[0,0,0],[1,0,0],[0,1,0],[.2,.2,-1],[.2,.2,1],[.3,.3,1]]
    assert intersection_count(sample,[[0,1,2],[3,4,5]])==(1,1)
    checks['synthetic_intersection_detected']=True
    (ROOT/'solids.json').write_text(json.dumps(checks,indent=2)+'\n')

if __name__=='__main__':
    run()
