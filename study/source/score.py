"""Offline scoring of frozen.md against the keeper's released readings.

Observation transcription lives here, so the build never requests a sealed URL.
Opening times and PDF hashes are the keeper's UTC request log, before redirects.
"""
import csv, hashlib, math
from datetime import datetime, timezone
from pathlib import Path
base = Path(__file__).resolve().parent.parent
fingerprint = '77b924a6cb7d808ad25d40073cd93a76335a450279ed50fc75f73d2ee630584a'
freeze = '2026-12-26T11:40:52Z'
public = datetime.fromtimestamp(1798285455,timezone.utc).isoformat().replace('+00:00','Z')
post = 'https://disco.tangle.tools/posts/66b0814622f045f8fc45b24e858b2e93'
assert hashlib.sha256((base/'frozen.md').read_bytes()).hexdigest()==fingerprint
assert (base/'prediction-hash.md').read_text().split()==[fingerprint,freeze]
sources = {
 1: ('Porto tee','11:45:42.412023','https://pages.up.pt/~up209751/pdfs/JFE2006_Tee_paper.pdf','9c2dc4afe459d3a020f39cb71ad62c07bb96b90f850d63f68b32342618f40c49'),
 2: ('Oak Ridge helium','11:45:35.488346','https://www.osti.gov/pages/servlets/purl/2429856','aa09c2e84c46dbc8cc3eea9e329ef40b9796c577ca2ab80fda8c46815990e20b'),
 3: ('Ceglie methane','11:45:43.320007','https://www.politesi.polimi.it/retrieve/0daecbe3-179c-45b5-907c-ed8cc2a9853c/2026_03_Ceglie.pdf','16585ca555e2091dfb7ba0a6026adfedbddf891cacbd6f81b6bbd99cc6c00c25'),
 4: ('DLR methane','11:45:45.387778','https://www.jstage.jst.go.jp/article/tastj/19/1/19_19.96/_pdf/-char/en','6943a45903b99be235e3c404da03b6514e3ad263913eba2a35f94a81fa850901'),
 5: ('DLR panels','11:45:55.517520','https://elib.dlr.de/213982/1/DLR-FB-2025-10%282%29.pdf','1ef7b5c74b3fd197b5922b0cfd06a571034c86860955865b34f6f428a239e851')}
def opened(i): return '2026-12-26T'+sources[i][1]+'Z'
assert freeze < public < min(map(opened,sources))
with open(base/'blind-predictions.csv',newline='') as fp:
    predictions=list(csv.DictReader(fp))
def triple(row):
    return tuple(float(row[key]) for key in ('central','low','high'))
def prediction(case,x):
    return triple(next(r for r in predictions if r['case']==case and r['x']==str(x)))
rows=[]
def add(i,quantity,point,predicted,observed,metric,allowance,group,reference,comment=''):
    y,lo,hi=predicted or ('','','')
    error=score=''
    status='unscored'
    if y!='' and observed is not None:
        if metric=='%': error=100*abs(y-observed)/abs(observed)
        elif metric=='K': error=abs(y-observed)
        elif metric=='factor': error=max(y/observed,observed/y)
        else: raise ValueError(metric)
        score=error/allowance
        status='over' if score>1 else 'within'
        if group=='diagnostic': status='unscored'
    obj=dict(case=sources[i][0],quantity=quantity,point=point,comparison=group,status=status,
        prediction=y,band_low=lo,band_high=hi,observed=observed,signed_difference=y-observed if error!='' else '',
        absolute_miss=error,metric=metric,allowance=allowance,miss_over_allowance=score,comment=comment,
        source=sources[i][2],location=reference,sha256_pdf=sources[i][3],frozen_sha256=fingerprint,
        frozen_utc=freeze,public_utc=public,public_link=post,opened_utc=opened(i))
    rows.append(obj)

# Tee. Read the separate coefficients at the nearest reported Reynolds number.
for x,a,b in [(0.,.98,-.015),(.2,.89,-.077),(.4,.83,-.039),(.5,.86,.036),(.6,.90,.097),(.8,.99,.244),(1.,1.11,None)]:
    for key,obs in [('side',a),('straight',b)]:
        add(1,'K31' if key=='side' else 'K32',f'x={x:g}',prediction('tee '+key,x),obs,'%',15,
            'near match' if obs is not None else 'missing','§3.1.1' if x==.5 else 'Figs. 3b, 4b',
            'Nearest split series, Re 32000 instead of 31000' if obs is not None else 'No straight coefficient at full diversion')
for x,obs in zip([0.,.2,.4,.6,.8,1.],[-.02,.10,.30,.57,.83,1.11],strict=True):
    p=tuple(x*a+(1-x)*b for a,b in zip(prediction('tee side',x),prediction('tee straight',x)))
    add(1,'Combined KD',f'x={x:g}',p,obs,'%',15,'diagnostic','Eq. 9, Fig. 17',
        'Re about 31000. Weighted sum of frozen components. Diagnostic only')
for case,data in [
    ('He Darcy',[.03266,.03156,.03070,.02911,.02813,.02740,.02667,.02606,.02569,.02557,.02544,.02544,.02544,.02544]),
    ('He Nu',[217,233,255,277,299,319,332,345,360,380,400])]:
    nu=case=='He Nu'
    for r,v in zip([p for p in predictions if p['case']==case],data,strict=True):
        add(2,'Nu vs compensated Nu' if nu else 'Darcy f','Re '+r['x'],triple(r),v,'%',20 if nu else 15,
            'diagnostic' if nu else 'direct','Fig. 5' if nu else 'Fig. 4',
            'Observed Nu multiplied by (Tb/Tw)^(-0.45). Temperature ratios unavailable' if nu else 'Adiabatic')
# Trial 1 has observations but insufficient independent inputs. No target inversion.
observed_T=[
 [705.7,708.3,713.6,713.0,715.5,714.9],[703.6,706.0,711.0,710.3,712.6,712.0],
 [691.2,693.0,697.2,696.4,698.3,697.7],[669.4,670.8,674.5,673.5,675.1,674.6],
 [653.2,654.3,657.6,656.6,657.9,657.4],[642.2,643.2,646.2,645.2,646.2,645.7]]
for run in (1,3):
    for j,dp in enumerate([4.85,6.09,9.09,11.97,14.85,17.55]):
        label=f'Trial {run}, point {j+1}'
        add(3,'Drop, bar',label,None,dp if run==1 else None,'%',15,'missing','Tables 4.1, 4.2 and 5.2',
            'P103–P104 includes nozzle and diffuser. Inputs incomplete')
        for xi,t in zip([.01,.15,.43,.57,.85,.99],observed_T[j],strict=True):
            add(3,'Base T, K',f'{label}, x/L={xi:g}',None,t if run==1 else None,'K',25,'missing','Table 3.1, Fig. 5.16',
                'Solder interface. Insufficient independent heating and geometry data')
# Four sectors. The registered output grid has 2 mm cells.
for sector,dp,temps in [
 ('S1',6.5,[347.6,406.1,461.7,483.3]),('S2',6.7,[375.2,394.5,422.5,None]),
 ('S3',4.9,[329.2,347.2,374.6,391.1]),('S4',4.9,[354.6,365.1,379.3,380.8])]:
    add(4,sector+' drop, bar','200 mm',prediction(sector+' drop','bar'),dp,'%',10,'near match','Table 6',
        'Manifold taps include entrance and exit losses absent from march')
    sampled=[]
    for x,cell,obs in zip([52,85,119,152],[52,84,118,152],temps,strict=True):
        p=prediction(sector+' wall',cell)
        pair=str(x)+' mm' if x==cell else f'{x} mm (model {cell})'
        add(4,sector+' wall, K',pair,p,obs,'K',25,
            'missing' if obs is None else 'direct' if x==cell else 'near match','Fig. 11',
            'No marker' if obs is None else 'Inferred hot face, calorimetric loading')
        if obs is not None: sampled.append((p,obs))
    add(4,sector+' sampled peak, K',f'{len(sampled)} markers',max(p for p,t in sampled),max(t for p,t in sampled),
        'K',25,'diagnostic','Fig. 11','Maxima over matched markers only. Full length maximum unknown')
for label,count in [('CP',151),('TV',133),('MV',645)]:
    add(5,'Rupture cycles',label,prediction(label,'cycles'),count,'factor',2,'direct','pp. 99–101, 109, 118, 138',
        'Crack detected after cycle 645, exact onset uncertain' if label=='MV' else 'Rupture, separate from deformation')
rows.sort(key=lambda r:-r['miss_over_allowance'] if r['miss_over_allowance']!='' else math.inf)
assert len(rows)==156,len(rows)
with open(base/'misses.csv','w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def number(x): return f'{x:.5g}' if x not in ('',None) else 'not on file'
def miss(r): return f"{r['absolute_miss']:.2f}"+{'%':'%','K':' K','factor':'×'}[r['metric']]
def worst(i,quantity):
    return miss(next(r for r in rows if r['case']==sources[i][0] and quantity in r['quantity']))
print('Helium',worst(2,'Darcy'),'Tee',worst(1,'K32'),'DLR',worst(4,'wall'),worst(4,'drop'))
report=[f"""# Five blind tests. None cleared the full allowance.

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams is the starting point.

The clearest warning came from the fired chamber. In sector S1 the calculation falls from 377 K to 366 K between the second and last probes while the measured estimate rises from 406 K to 483 K. Even a constant shift that fixes the first reading leaves the trend wrong. The engine temperatures should be read as sensitivity estimates.

## What was frozen

The [public commitment]({post}) records `{fingerprint}` for [the frozen file](frozen.md) at {freeze}. The public post is dated {public}. It preceded all five source openings. It committed equations, conditional predictions, bands and allowances. The [numerical rows](blind-predictions.csv) were produced after the keeper released inputs. Those rows themselves were never publicly prehashed.

|Source and opening, UTC on 26 Dec 2026|Finding|
|---|---|
|[Porto]({sources[1][2]}) {sources[1][1]}|Nearest separate series fails. Worst side {worst(1,'K31')}, straight {worst(1,'K32')} against 15%. Exact split series at Re 31,000 unavailable.|
|[Oak Ridge]({sources[2][2]}) {sources[2][1]}|Friction fails at {worst(2,'Darcy')} against 15%. Below the 30% repair trigger. Heat unscored.|
|[Ceglie]({sources[3][2]}) {sources[3][1]}|Unscored. The independent inputs needed for pressure and wall temperature are incomplete.|
|[DLR chamber]({sources[4][2]}) {sources[4][1]}|Fails. Worst wall miss {worst(4,'wall')} against 25 K. Worst pressure discrepancy {worst(4,'drop')} against 10%.|
|[DLR panels]({sources[5][2]}) {sources[5][1]}|Fails. CP and TV miss the factor of two. Predicted TV < CP = MV. Observed TV < CP < MV. The tie misses the required order.|

## Reading the comparisons

The [complete ledger](misses.csv) gives every point, the original sensitivity band, signed difference, PDF digest, hash time and source opening time. The rows below rank each numerical comparison by its absolute miss divided by the original allowance. A value above one exceeds the allowance. Relative errors use the magnitude of the observed value. For cycles, the miss is the larger of predicted divided by observed and its reciprocal, divided by two in the last column. Digitising precision is separate from uncertainty in the experiment.

* The tee coefficients use the nearest reported separate series at Re 32,000. Figures 3b and 4b resolve about ±0.01 and ±0.004, with half-split numbers printed in the text. Negative straight coefficients matter. A small denominator makes even a small absolute error large in percent.
* Helium friction comes from Figure 4, about ±0.00013 in f and ±400 in Re. Each friction miss exceeds 15%. No measured longitudinal Ra or equivalent sand grain was available on that tube. The frozen fallback was 20 µm.
* Chamber temperatures in Figure 11 are hot-face estimates inferred from probes. Reading precision is about ±0.5 K. The model uses 52 and 152 mm directly. The 85 and 119 mm probes are halfway between 2 mm cell starts. The stored predictions use **84 and 118 mm**, the lower of the equally near cells. No interpolation was added after opening. Pressure observations span manifold taps and include losses omitted by the passage model. Table 6 prints both pressures to 0.1 bar.
* The panel end point is rupture. MV cracked by the inspection after cycle 645. Earlier loss of useful shape is a different end point. The low-cycle rule was a guess and does not represent creep or material differences.
"""]
def table_for(groups):
    out=['|Quantity|Point|Predicted [band]|Observed|Miss|Allowed|Ratio|',
         '|---|---|---:|---:|---:|---:|---:|']
    for r in rows:
        if r['comparison'] not in groups: continue
        kind=' †' if r['comparison']=='near match' else ''
        units={'%':'%','K':' K','factor':'×'}[r['metric']]
        pred=f"{number(r['prediction'])} [{number(r['band_low'])}, {number(r['band_high'])}]"
        out.append(f"|{r['quantity']}{kind}|{r['point']}|{pred}|{number(r['observed'])}|{miss(r)}|{r['allowance']}{units}|{r['miss_over_allowance']:.3f}|")
    return '\n'.join(out)
report.extend(['## Direct and nearest comparisons\n\n† marks a difference in Reynolds number, location or pressure span as described above. These near matches cannot establish passage of an exact test.\n',
               table_for({'direct','near match'}),'''
## Different quantities, shown separately

These numerical gaps never earn a pass. The same thresholds are shown for scale only.

* Oak Ridge Figure 5 plots Nu × (Tb/Tw)⁻⁰·⁴⁵, with reading precision about ±2. The frozen result predicts ordinary Nu. Without the local ratios, the heat miss against the 20% allowance is **not on file**.
* Porto Figure 17 gives combined dissipation near Re 31,000, read to about ±0.01. The derived prediction combines both frozen components as x K31 + (1 − x) K32. The combined coefficient was unavailable as a separate frozen target.
* The chamber peak below is the maximum over matched probe sites in each series. The true maximum anywhere on the wall was not measured. At S2 only three markers are available.
''',table_for({'diagnostic'}),'''
## Missing comparisons

The straight outlet at complete diversion has no coefficient on file. S2 has no 152 mm experimental marker. Their predictions are retained in the ledger.

Ceglie gives nominal hydraulic diameter and Reynolds numbers. Independent dimensional heated length, side lengths, flow rates and a spatially imposed heat input are missing. The thesis fits heating to measured outlet temperature. Reversing that fit would use the test answer as an input. The frozen rule therefore produces **no score** against 15% and 25 K. The ledger includes all six clean-trial pressure differences and 36 solder-interface readings, plus the missing later trial. Pressure taps span a nozzle and diffuser. Base temperatures refer to a solder interface. Neither quantity fixes a passage-only boundary condition.

The four-of-five gate, including a successful Haynes methane comparison, remains unmet. Rebuild this ledger offline with `python source/score.py` after generating the predictions. The script holds the keeper's transcribed observations and opening log.
'''])
(base/'misses.md').write_text('\n'.join(report))
