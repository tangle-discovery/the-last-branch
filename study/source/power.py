"""Re-screen the entire finite family on a finer axis for each heat law."""
import search as S
import csv, numpy as np
from scipy.optimize import brentq
from thermal import digest,solve,ROOT
def main():
    S.inputs(4)
    options=[a for a in S.choices() if not S.exact(a)]
    rows=[]
    for ks in reversed(S.skins):
        for power in [.266,.4092585190571006,.487,.60]:
            S.ref['exponent']=power
            loss,temp=S.screen(options,ks)
            shortlist=sorted(np.flatnonzero(loss<=S.budget),key=temp.__getitem__)[:8]
            trials=[]
            for i in shortlist:
                a=options[i]
                q=solve(a,1,ks,exponent=power,refine=4)
                trials.append((q['peak'],i,q))
            T,i,q=min(trials)
            a=options[i]
            r=solve(a,1,ks,exponent=power,refine=16,n=12)
            rows.append(dict(source_geometry=S.sha,geometry=digest(a),width_mm=a['width'],outer_mm=a['depth'][0],shoulder_mm=a['depth'][2],depth_mm=a['depth'][3],count=a['count'][3],mass_kg_s=S.g['mass'],grain_um=ks,power=power,T68=T,dp68_bar=q['loss']+S.feed,T260=r['peak'],dp260_bar=r['loss']+S.feed,inside_cap=r['loss']<=S.budget,z_mm=r['location'],extrapolated=r['bulk_extrapolation']))
            print(ks,power,round(r['peak'],3),round(r['loss']+S.feed,3),flush=True)
    with (ROOT/'power.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
