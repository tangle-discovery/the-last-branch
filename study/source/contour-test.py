"""Compare two contours at the same weakest local feed. No pressure rebalancing."""
import hashlib,json,subprocess
from pathlib import Path
import numpy as np
import thermal

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def read(path):
    return json.loads(path.read_text())
def sha(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def require(check):
    if not check: raise ValueError('Contour or geometry audit failed')

def load():
    base=read(HERE/'geometry.json')
    key=thermal.digest(base)
    curve=read(ROOT/'contour.json')
    audit=read(ROOT/'reconstructed.json')
    require(curve['source_geometry']==audit['source_geometry']==key==read(ROOT/'table.json')['geometry'])
    require(sha({k:curve[k] for k in ('unit','z','r')})==curve['geometry']==audit['contour_geometry'])
    require(sha(audit['parameters'])==audit['geometry'])
    require(np.all(np.diff(curve['z'])<0) and curve['unit']=='mm' and len(curve['z'])==187)
    require(np.allclose(np.median(curve['rays_mm'],axis=1),curve['r'],rtol=0,atol=1e-12))
    require(hashlib.sha256((ROOT/'reconstructed.3mf').read_bytes()).hexdigest()==audit['file_sha256'])
    require(read(ROOT/'parent-comparison.json')['geometry']==key)
    return base,key,curve

def cases():
    # Independent and adjusted network shares. Use 384 mouths in each solve.
    js="""const E=require('./evaluate.js'),g=require('./geometry.json'),T=require('../table.json'),out=[]
    for(const calibrated of [false,true]){
      for(const [name,mask,i] of [['whole',-1,0],['one shut',-2,0],['opposite',65537,0],['siblings',3,0],['single',1,0],['whole rough',-1,7]]){
        const t=E(g,T,mask,i,.6,calibrated,12)
        out.push({name,mask:mask>>>0,ks_um:T.skins[i],flow_source:calibrated?'parent adjustment':'independent',
          network_mass_kg_s:t.mass,min_share:t.minShare,network_head_error_bar:t.headError})
      }
    }
    console.log(JSON.stringify(out))"""
    return json.loads(subprocess.check_output(['node','-e',js],cwd=HERE))

def pair_geometry(base,curve):
    zs=[i for i in curve['z'] if base['z'][0]>=i>=base['z'][-1]]
    steps={(z+w)/2:(m,n) for z,w,m,n in zip(base['z'],base['z'][1:],base['count'],base['count'][1:]) if m!=n}
    points=sorted(set(zs+base['z']+list(steps)),reverse=True)
    z=[];n=[]; count=base['count'][0]
    for p in points:
        if p in steps:
            n.extend(steps[p])
            z.extend([p,p])
            count=steps[p][1]
        else:
            z.append(p)
            n.append(count)
    def interp(obj,k):
        return np.interp(z,obj['z'][::-1],obj[k][::-1]).tolist()
    gs=[dict(base,z=z,count=n,depth=interp(base,'depth'),r=interp(obj,'r')) for obj in (base,curve)]
    require(len(set(z))==len(points) and len(z)==len(points)+3)
    return len(zs),gs

def explicit(g,refine):
    require(refine==1)
    return [(z,r*.001,d*.001,count) for z,r,d,count in zip(g['z'],g['r'],g['depth'],g['count'])]

def march(g,case):
    ans=thermal.solve(g,case['min_share'],case['ks_um'],n=8)
    peak=max(ans['sections'],key=lambda x:x['wall'])
    return dict(geometry=ans['geometry'],peak_K=ans['peak'],peak_z_mm=ans['location'],
        bulk_at_peak_K=peak['bulk'],outlet_K=ans['sections'][-1]['bulk'],jacket_bar=ans['loss'],
        energy_error=ans['energy'],bulk_extrapolation=ans['bulk_extrapolation'])

def main():
    base,key,curve=load()
    count,geoms=pair_geometry(base,curve)
    results=cases()
    orig=thermal.stations
    try:
        # Use the existing march unmodified. Only its station iterator differs.
        thermal.stations=explicit
        for run in results:
            a,b=[march(g,run) for g in geoms]
            run.update(original=a,measured=b,delta_K=b['peak_K']-a['peak_K'],
                       delta_bar=b['jacket_bar']-a['jacket_bar'])
            print(run['flow_source'],run['name'],run['min_share'],a['peak_K'],b['peak_K'],a['jacket_bar'],b['jacket_bar'],flush=True)
    finally:
        thermal.stations=orig
    thermal.write_result('contour-results.json',dict(geometry=key,contour_geometry=curve['geometry'],
        acquired=len(curve['z']),inside=count,stations=len(geoms[0]['z']),n=8,sub=12,
        common_mesh_geometries=geoms,results=results))
if __name__=='__main__': main()
