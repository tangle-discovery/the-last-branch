"""Exploratory point histories. Never convert a coupon result to firing count."""
from pathlib import Path
import csv,json,math
from thermal import solve,section,digest
root=Path(__file__).resolve().parent.parent
load=lambda name:json.loads((root/name).read_text())
source=load('source/geometry.json')
redrawn=load('redrawn.json')
checks=load('redraw-checks.json')
assert digest(source)==redrawn['source_geometry']==checks['source_geometry']
assert digest(redrawn['candidate'])==checks['geometry']==redrawn['geometry']
assert digest(checks['matched'])==checks['baseline_geometry']
# Park et al., NASA 20220016247, slide 14. Bulloch et al. Table 2.
E=80000.0 # MPa, constant approximate modulus
alpha={400:17.1,500:17.7,600:18.2,700:18.7,800:19.4} # microstrain/K
# Demeneghi et al. Tables 5 and 6. Temperature (C), total range (%),
# mean cycles, standard deviation, stress on first and midlife cycles (MPa).
fatigue=[
 [400,.7,2468,787,136.8,127.0],[400,1,1131,175,144.3,129.7],[400,2,237,156,156.7,148.5],
 [600,.7,2290,283,113.9,96.4],[600,1,843,160,114.0,97.6],[600,2,244,49,119.6,102.4],
 [800,.7,1793,31,69.9,55.7],[800,1,500,6,69.6,57.9],[800,2,163,68,71.1,57.6]]
def lerp(curve,x):
    if not min(curve)<=x<=max(curve): raise ValueError('No property coverage')
    a=max(i for i in curve if i<=x)
    b=min(i for i in curve if i>=x)
    return curve[a] if a==b else curve[a]+(curve[b]-curve[a])*(x-a)/(b-a)
def expansion(C,mode):
    if mode=='secant':
        return 1e-6*((C-20)*lerp(alpha,C)-(400-20)*alpha[400])
    knots=[a for a in alpha if a<C]+[C]
    return sum(.5e-6*(b-a)*(lerp(alpha,a)+lerp(alpha,b)) for a,b in zip(knots,knots[1:]))
# Loewenthal and Ellis, NASA/TM–2011-215493 Eq. 2, Tables XIX(c), XX(c).
# As-extruded, B1=B2=0. Literal 273 in the fitted regression.
def coupon(C,stress):
    x=math.log10(stress)
    return dict(temperature_C=C,stress_MPa=stress,
        rate_per_s=10**(13.192+(-30765.830+7868.689*x)/(C+273)),
        rupture_h=10**(-15.593+(26866.373-6830.686*x)/(C+273)))
def hold(stress):
    # Fixed mechanical strain at 500 C. Test only within the tensile span
    # of the as-extruded specimens, Table VI, runs 4,5,9,11 and 47.
    if not 92<=stress<=130:return None
    r=coupon(500,stress)
    n=7868.689/773
    p=6830.686/773
    # Exact integration for a dimensionless elapsed time of t/1s = 1.
    b=(n-1)*E*r['rate_per_s']/stress
    s1=stress*(1+b)**(-1/(n-1))
    if s1<92:return None
    # Integral dt / (3600 * rupture hours at instantaneous stress).
    j=1-p/(n-1)
    fraction=math.expm1(j*math.log1p(b))/(j*b*3600*r['rupture_h'])
    return dict(**r,stress_after_MPa=s1,creep_strain=(stress-s1)/E,rupture_time_fraction=fraction)
def history(C,R,stress_index=5,mode='integral',creep=False,n=100,scale=1):
    # Uniaxial elastic-perfectly-plastic point at the most heated surface.
    # Cycle endpoint is a chosen mathematical reference, not a measured history.
    caps={row[0]:scale*row[stress_index] for row in fatigue if row[1]==1}
    path=[400+(C-400)*j/n for j in range(n+1)]
    if 400<500<C and 500 not in path:path.append(500.)
    path.sort()
    cycle=path+path[-2::-1]
    plastic=visc=0.
    loops=[]
    for rep in range(3):
        trace=[];work=0.;sensitivity=None
        for j,T in enumerate(cycle):
            d=-R*expansion(T,mode)
            cap=lerp(caps,T)
            trial=E*(d-plastic-visc)
            stress=min(cap,max(-cap,trial))
            inc=(trial-stress)/E
            plastic+=inc
            work+=stress*inc
            assert abs(stress-E*(d-plastic-visc))<1e-8
            trace.append([T,d,stress,plastic,visc])
            if creep and j>=len(path) and T==500:
                sensitivity=hold(stress)
                if sensitivity is None:return None
                stress=sensitivity['stress_after_MPa']
                visc+=sensitivity['creep_strain']
                assert abs(stress-E*(d-plastic-visc))<1e-8
                trace.append([T,d,stress,plastic,visc])
        delta=lambda i:max(t[i] for t in trace)-min(t[i] for t in trace)
        loops.append(dict(mechanical_range_pct=100*delta(1),plastic_range_pct=100*delta(3),
            stress_range_MPa=delta(2),hot_stress_MPa=trace[len(path)-1][2],
            cool_stress_MPa=trace[-1][2],plastic_work_MJ_m3=work,
            irreversible_increment_pct=100*((plastic+visc)-(trace[0][3]+trace[0][4])),
            tensile_coupon_sensitivity=sensitivity))
    return dict(restraint=R,loop_1=loops[0],loop_3=loops[-1],
        repeat_error_pct=abs(loops[-1]['plastic_range_pct']-loops[-2]['plastic_range_pct']))
def point(G,z,state):
    # Recompute the exact 32-cell-scale section from the refined transport
    # solution. Wall temperature does not feed back into bulk or h here.
    a=next(a for a in state['sections'] if a['z']==z)
    pitch=2*math.pi*a['r']*.001/a['count']
    rise,res=section(pitch,G['width']*.001,a['depth']*.001,G['wall']*.001,a['h'],a['q'],n=32)
    K=rise+a['bulk']
    C=K-273.15
    result=dict(geometry=digest(G),z_mm=z,bulk_K=a['bulk'],wall_K=K,wall_C=C,
                section_energy_error=res,cycles_to_failure=None)
    if not 500<C<=800:
        return dict(**result,reason='Outside the selected material temperature interval')
    result['history']=[]
    for R in (0.,.25,.5,1.):
        elastic=history(C,R)
        alt=history(C,R,mode='secant')
        upper=history(C,R,stress_index=4)
        refined=history(C,R,n=200)
        elastic.update(secant_sensitivity=alt['loop_3'],first_cap_sensitivity=upper['loop_3'],
           half_cap_sensitivity=history(C,R,scale=.5)['loop_3'],
           step_error_pct=abs(elastic['loop_3']['plastic_range_pct']-refined['loop_3']['plastic_range_pct']),
           hypothetical_transfer=history(C,R,creep=True))
        assert elastic['loop_3']['plastic_work_MJ_m3']>=0
        if R==0:assert elastic['loop_3']['plastic_range_pct']==0
        result['history'].append(elastic)
    return result
def run():
    report=dict(source_geometry=digest(source),geometry=checks['geometry'],baseline_geometry=checks['baseline_geometry'],
       restraint_fractions=[0,.25,.5,1],reference_C=400,modulus_MPa=E,thermal_expansion_per_million_K=alpha,
       coupon_columns=['C','range_pct','mean_cycles','sd_cycles','first_MPa','mid_MPa'],coupons=fatigue,
       as_extruded_run40_fit=coupon(650,35),as_extruded_log_residual_factors=[10**.238,10**.220],
       time_fraction_is_not_cycle_life=True,engine_life=None)
    for name,G,reference in zip(['candidate','matched'],[redrawn['candidate'],checks['matched']],checks['checks'][-1]):
        assert digest(G)==reference['geometry']
        field=solve(G,1,50,n=2,refine=16)
        assert len(field['sections'])==reference['sections']
        assert abs(field['loss']+redrawn['feed_bar']-reference['loss_bar'])<1e-6
        throat=point(G,0,field)
        critical=point(G,reference['peak_z_mm'],field)
        assert abs(critical['wall_K']-reference['peak_K'])<1e-6
        report[name]=dict(throat=throat,critical=critical,loss_bar=reference['loss_bar'])
    with open(root/'fixed-skin.csv') as fp:
        raw=next(r for r in csv.DictReader(fp) if r['adjustment']=='raw' and float(r['grain_um'])==50)
    assert raw['geometry']==digest(source)
    share=float(raw['min_share'])
    report['posted']=dict(share=share,domain=raw['valid']=='true',
        throat=point(source,0,solve(source,share,50,n=2,refine=16)))
    return report
if __name__=='__main__':
    report=run()
    (root/'cycle.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for part,kind in [('candidate','throat'),('candidate','critical'),('matched','throat')]:
        a=report[part][kind]
        print(part,kind,a['wall_K'])
        for b in a.get('history',[]):
            l=b['loop_3']
            print(b['restraint'],l['mechanical_range_pct'],l['plastic_range_pct'],l['hot_stress_MPa'],b['step_error_pct'],b['hypothetical_transfer'] and b['hypothetical_transfer']['loop_3']['tensile_coupon_sensitivity'])
    print(report['posted'])
    # Generate the companion reading from the same matched fields.
    text=['''# Even the cooler groove can yield on reversal

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams supplied the starting geometry.

**Exploratory calculation. The available data cannot bound firings or rank the two shapes by life.** How firmly the surrounding metal holds the copper changes whether the same point continues to deform plastically on reversals.

## A point on each hot face

The [equal-loss comparison](search.md) uses 50 µm equivalent sand grain at nominal flow. The comparator follows the posted contour with its groove depths multiplied to match the candidate's pressure loss. The candidate's hottest point moved away from the throat. That change is why both locations appear below.

The guessed cycle takes one surface point from 400 °C to the local steady hot temperature and back. The reference of 400 °C keeps the comparison inside the chosen material tables. It has no measured connection to a cold engine. The fraction restrained is the part of free expansion blocked by the surroundings. A zero fraction gives zero mechanical strain in this one-dimensional thought experiment. The other fractions below are guesses too.

|Location|Wall K|Expansion blocked|Mechanical range|Plastic range on loop 3|Stress at hot end|
|---|---:|---:|---:|---:|---:|''']
    locations=[('Matched throat',report['matched']['throat']),('Candidate throat',report['candidate']['throat']),
        ('Candidate peak',report['candidate']['critical'])]
    for label,pt in locations:
        for item in pt.get('history',[])[1:]:
            v=item['loop_3']
            text.append(f"|{label}, z = {pt['z_mm']:g} mm|{pt['wall_K']:.1f}|{item['restraint']:.0%}|{v['mechanical_range_pct']:.3f}%|{v['plastic_range_pct']:.3f}%|{v['hot_stress_MPa']:.1f} MPa|")
    text.append(f"""
The matched loss is {report['matched']['loss_bar']:.2f} bar. The unmodified posted shape is a separate case. Its raw 50 µm full-tree calculation gives a minimum flow share of {report['posted']['share']:.3f} and a diagnostic throat temperature of {report['posted']['throat']['wall_K']:.0f} K. The flow and material limits both fail for that point, so its strain remains unresolved.

## Why the strain depends on the assumptions

The thermal march uses the 260-station spacing and the 32-cell transverse refinement of the paired calculation. The wall field does not feed back into the imposed heat flux or the bulk march. This script therefore resolves the selected solid sections at that refinement and checks the peak and pressure against [the paired fields](redraw-checks.json).

At temperature T the imposed mechanical strain is minus the restraint fraction times the integral of expansion coefficient from the reference to T. At each step the trial stress is `E × (mechanical strain − plastic strain − creep strain)`. The model clips the stress to a symmetric interval and carries excess strain into the plastic part. Negative stress means compression. Report the maximum minus minimum at the same point, including the return. Compare 100 with 200 increments each way. The [numerical file](cycle.json) includes the first and third loops and the change on refinement.

[Park et al., NASA slide 14](https://ntrs.nasa.gov/api/citations/20220016247/downloads/ASTM_ICAM_Material%20Properties_10-31-2022_FInal.pdf#page=14) give temperature-dependent GRCop-42 expansion coefficients. Treating these as local slopes is an assumption. A second calculation treats them as means from 20 °C. [Bulloch et al., Table 2](https://damassets.autodesk.net/content/dam/autodesk/www/pdfs/effect-of-interface-orientation-in-laser-powder-bed-fusion.pdf#page=3) give an approximate elastic modulus of 80 GPa. Holding it fixed is another assumption.

The stress ceiling is a proxy. Interpolate the 1% strain-range midlife stresses from [Demeneghi et al., Tables 5–6](https://doi.org/10.1111/ffe.14526) in temperature, and try the tabulated values as a symmetric cap. This is an idealisation of their cyclic response. There is no independently identified yield surface here. Test first-cycle values and half the midlife values as separate sensitivities, including the effect of interpreting a tabulated stress as a full range.

|Full restraint, plastic range on loop 3|Midlife proxy|First-cycle proxy|Half cap|Mean expansion interpretation|
|---|---:|---:|---:|---:|""")
    for label,pt in locations:
        if 'history' in pt:
            h=pt['history'][-1]
            text.append('|'+label+'|'+''.join(f"{h[k]['plastic_range_pct']:.3f}%|" for k in ('loop_3','first_cap_sensitivity','half_cap_sensitivity','secant_sensitivity')))
    text.append('''
## A tensile creep check with a different material history

The hot point is compressed in this model. Applying a positive tensile rupture law to its absolute stress would erase that distinction. Instead, a **separate hypothetical transfer** pauses the mathematical return at 500 °C for one second under constant mechanical strain. It uses only tension in the 92 to 130 MPa span of the as-extruded tests. A dash indicates no eligible transfer. This invented duration lets us compare rates on a common scale.

[Loewenthal and Ellis, NASA/TM-2011-215493, Eq. 2 and Tables VI, XIX and XX](https://ntrs.nasa.gov/api/citations/20120001785/downloads/20120001785.pdf#page=48) report constant-load regressions for as-extruded material. Assuming those steady rates apply instantaneously during relaxation is unverified. With the fitted rate A σⁿ, integrate dσ/dt = −E A σⁿ at fixed strain and feed the relaxed stress and creep strain back into the return path. The time fraction integrates dt divided by the stress-dependent fitted rupture time. It is a diagnostic with no fatigue interaction rule.

|Full restraint, loop 3|Tensile stress change, MPa|Creep increment, microstrain|Rupture time fraction|
|---|---:|---:|---:|''')
    for label,pt in locations:
        x=pt.get('history',[{}])[-1].get('hypothetical_transfer')
        if x:
            h=x['loop_3']['tensile_coupon_sensitivity']
            text.append(f"|{label}|{h['stress_MPa']:.3f} to {h['stress_after_MPa']:.3f}|{1e6*h['creep_strain']:.3f}|{h['rupture_time_fraction']:.3g}|")
        else:text.append(f"|{label}|–|–|–|")
    fit=report['as_extruded_run40_fit']
    text.append(f"""
A separate check at the published run 40 condition, 650 °C and 35 MPa, gives {fit['rate_per_s']:.3g} per second and {fit['rupture_h']:.3g} hours from the regressions. Their logged residual errors correspond to factors of 1.73 and 1.66. They provide no scatter bound for a printed liner.

## Where the conversion to life breaks

[Demeneghi et al.](https://www.researchgate.net/publication/388010818_Effect_of_Surface_Finish_and_Temperature_on_Low_Cycle_Fatigue_Behavior_of_GRCop-42) report the following isothermal polished GRCop-42 observations. Each cell gives mean cycles to failure ± one standard deviation for three specimens. Headings are **total** strain range. Comparing a plastic range alone to these columns would be incorrect.

|Temperature|0.70%|1.00%|2.00%|
|---|---:|---:|---:|""")
    for temp in [400,600,800]:
        text.append(f'|{temp} °C|'+''.join(f'{r[2]:,} ± {r[3]:,}|' for r in fatigue if r[0]==temp))
    text.append('''
At 600 °C and 0.70%, [NASA and Blue Origin, Table 6](https://ntrs.nasa.gov/api/citations/20220008606/downloads/GRCop42%20MP%20BO%20ACO%20Draft_final.pdf#page=29) report 3,491 cycles for one polished specimen. Their end point was half peak load or earlier fracture. Neither data set establishes time to a wall leak.

[Hannum and Price, NASA TP-1834](https://ntrs.nasa.gov/api/citations/19810011648/downloads/19810011648.pdf#page=20) observed continuing shape change before cracking in different copper liners. The point model cannot reproduce pressure-driven bulging, thinning, multiaxial restraint, crack growth or their feedback on heat flow. The real cycle, alloy state, surface flaws, stress relaxation and failure criterion are unknown. Repeating a closed strain loop or dividing a fitted rupture time by a guessed exposure cannot supply the missing firing count.

Rebuild with `python source/cycle.py` after the paired comparison and fixed-skin table. Each point carries its geometry hash in the numerical file.
''')
    (root/'cycle.md').write_text('\n'.join(text))
