"""An exponent test conditional on two retained geometries. No data are fit."""
import json,csv
from scipy.optimize import brentq
from thermal import ROOT,digest,solve,write_result
from search import choices,g,sha
options={digest(x):x for x in choices()}
power=list(csv.DictReader((ROOT/'power.csv').open()))
assert all(x['source_geometry']==sha for x in power)
def compare(a,b):
    fits={}
    def diff(p):
        vals=[solve(item,share,ks,exponent=p,refine=4,n=8) for item,share,ks in (a,b)]
        fits[str(p)]=[dict(K=r['peak'],property_extrapolation=r['bulk_extrapolation']) for r in vals]
        return vals[0]['peak']-vals[1]['peak']
    lo,hi=.2,.85
    root=brentq(diff,lo,hi,xtol=1e-6) if diff(lo)*diff(hi)<0 else None
    return dict(conditions=[dict(geometry=digest(item),share=share,ks_um=ks) for item,share,ks in (a,b)],power=root,trials=fits)
def best(p):
    row=min((r for r in power if abs(float(r['power'])-p)<1.e-6 and r['inside_cap']=='True'),key=lambda r:float(r['T260']))
    return options[row['geometry']],1,float(row['grain_um'])
rows=[r for r in csv.DictReader((ROOT/'fixed-skin.csv').open()) if r['adjustment']=='anchored']
def fixed(i):
    assert rows[i]['geometry']==sha
    return g,float(rows[i]['min_share']),float(rows[i]['grain_um'])
q=dict(geometry=sha,sections=68,n=8,fixed_ends=compare(fixed(0),fixed(-1)),
       fixed_near_low=compare(fixed(3),fixed(4)),redrawn=compare(best(.266),best(.40925852)))
write_result('crossover.json',q)
print([(k,x['power']) for k,x in q.items() if isinstance(x,dict)])
