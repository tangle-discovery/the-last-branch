"""Repeat the small-grain sign change on three paired section meshes.
Flow shares come from the live hydraulic calculation and are held fixed at each resolution.
"""
import json,csv
from thermal import ROOT,solve,digest,gci,write_result
g=json.loads((ROOT/'source/geometry.json').read_text())
rows=list(csv.DictReader((ROOT/'contrast.csv').open()))
assert all(r['geometry']==digest(g) for r in rows)
checks=[]
for r in rows:
 if (r['K'],r['j'],r['grain_um'])!=('0.6','1','3.125'):continue
 for exponent,field in [(.266,'delta_0266_K'),(.4092585190571006,'delta_K'),(.487,'delta_0487_K')]:
  meshes=[]
  for scale in (1,2,4):
   pair=[solve(g,float(s),ks,exponent=exponent,n=8*scale,refine=scale) for ks,s in [(.5,r['from_min_share']),(3.125,r['min_share'])]]
   assert all(a['geometry']==digest(g) for a in pair)
   meshes.append(dict(n=8*scale,sections=len(pair[0]['sections']),unshifted_K=[a['peak'] for a in pair],
          delta_K=pair[1]['peak']-pair[0]['peak'],outside=any(a['bulk_extrapolation'] for a in pair),energy=max(a['energy'] for a in pair)))
  delta=[row['delta_K'] for row in meshes]
  checks.append(dict(baseline=r['baseline'],exponent=exponent,shares=[float(r['from_min_share']),float(r['min_share'])],meshes=meshes,
   paired_gci=gci(delta),page_delta_K=float(r[field]),page_minus_finest_K=float(r[field])-delta[-1]))
  print(r['baseline'],exponent,delta,checks[-1]['paired_gci'],flush=True)
assert len(checks)==6
write_result('contrast-check.json',dict(geometry=digest(g),grain_um=[.5,3.125],fixed_hydraulics=True,checks=checks))
