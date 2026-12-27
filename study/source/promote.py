"""Keep first search as a control and carry the refined 50 µm choice through the audits."""
import search as S
import csv,shutil
from thermal import ROOT,write_result,solve,digest
rows=list(csv.DictReader((ROOT/'power.csv').open()))
r=next(r for r in rows if float(r['grain_um'])==50 and abs(float(r['power'])-.4092585190571)<1e-9)
assert r['source_geometry']==S.sha and r['inside_cap']=='True'
g=next(x for x in S.choices() if digest(x)==r['geometry'])
for a,b in [('redrawn','first-design'),('redraw-checks','first-checks')]:
    shutil.copyfile(ROOT/(a+'.json'),ROOT/(b+'.json'))
S.inputs(16)
base=S.matched(float(r['dp260_bar'])-S.feed,50)
write_result('redrawn.json',dict(geometry=digest(g),source_geometry=S.sha,feed_bar=S.feed,
    candidate=g,matched_candidate=base,detail=r,sections=solve(g,1,50,refine=16,n=12)['sections']))
S.fine()
