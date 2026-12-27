# How much heat transfer came with the extra drag?

In the nine rough CO₂ cases, measured Darcy friction averaged **2.057 times** the smooth prediction and measured Nusselt number averaged **1.290 times** the smooth prediction. The smooth reference is calculated at each observation's Reynolds and Prandtl numbers. A second experiment with water measured drag only.

## Searle et al. | [OSTI 1819281](https://www.osti.gov/servlets/purl/1819281#page=22)

**Figure 5 changed the sign of the correction.** The conclusion says friction was lower than Colebrook. Table 5 has all nine rough central values above it, as drawn. For example, C3 is 0.0322 ± 0.0016 against 0.0279. Figure 6 shows the same heat data twice. C3 has Nu 1134.40 ± 57.21 against 1584.51 from rough Gnielinski. Figure 7 combines the two measurements.

I fit a constant to each measured / predicted ratio by equal-weight least squares. Each column uses its own printed Table 5 denominator. The rough Gnielinski column already uses uncorrected Colebrook. Applying both corrections in series would change the baseline.

| Tube | f / Colebrook | Nu / rough Gnielinski | Nu / Norris | f / smooth | Nu / smooth |
|---|---:|---:|---:|---:|---:|
| B | 1.0530 | 0.6971 | 0.7595 | 2.2165 | 1.3726 |
| C | 1.1444 | 0.7264 | 0.7232 | 2.2332 | 1.3267 |
| D | 1.0699 | 0.7576 | 0.7824 | 1.7226 | 1.1711 |
| All | **1.0891** | **0.7270** | **0.7550** | **2.0574** | **1.2901** |

* **Measurement uncertainty.** Table A1 and §2.3 give approximate 95% half widths, twice the authors' RMS uncertainty. They span 4.97–6.68% of f and 1.35–5.39% of Nu. The heat measurements depend on Wilson plot slopes. Some friction error bars reach Colebrook.
* **Transfer among specimens.** Withhold each entire tube, fit the other two, and predict the three held observations. Mean absolute errors relative to observations are 5.05% for f and 4.49% for Nu with Gnielinski. Signed errors run from −8.03% to +9.16% and −11.38% to +7.92% respectively. These are three internal checks. A new-fluid prediction interval is not on file.
* **Joint fit.** Fitting log(Nu/Nu₀) against log(f/f₀) through the origin gives exponent 0.3607, ranging from 0.3322 to 0.3773 on omission of one tube. This uses measured friction. The exponent lies near one third, which helps explain why the Figure 7 index (Nu/Nu₀)/(f/f₀)^(1/3) spans only 0.948–1.113. This is a descriptive fit. It cannot establish a gain in a different system.
* **Domain.** Three DMLS specimens, supercritical CO₂, Re 88,400–367,000, Pr 1.48–1.67. C occupies the highest Re range. The conventional tube A has no measured f in A1 and is excluded. Table 1 and Table 5 give equivalent roughness ratios B 0.00730, C 0.00358, D 0.00285 using the paper's approximate 8 Ra. I used these numbers where figure legends differ. Recomputing Eqs. 4 and 5 from rounded inputs agrees within 0.47% for Gnielinski and 0.20% for Colebrook.

## Gradl, Cervone and Colonna | [DOI 10.1016/j.matdes.2025.113673](https://doi.org/10.1016/j.matdes.2025.113673)

[Figure 18, upper left](https://repository.tudelft.nl/file/File_b094d689-81da-4206-ad83-d5d5a845e82c#page=20) contains 240 square markers. There are 40 distinct horizontal positions, each repeated six times. The coordinates are approximate readings from PDF marker centres. With x = Ra/Dh2 and y = Ks/Dh2, Eq. 8 uses Dh2 = √Ameas − 2Sk, where Sk is core texture height in the same length unit. These are square LP-DED channels tested with water, Re 17,011–122,818 (§§2.3 and 3, Eqs. 8–9).

| Estimate | Slope | Intercept | R² |
|---|---:|---:|---:|
| Table 5 and §3.5 | 10.535 | −0.0169 | 0.95 |
| Refit, x ≈ 0.001336–0.008650 | 10.53507 | −0.016877 | 0.949996 |
| Omit each distinct x in turn | 10.383–10.716 | −0.017268 to −0.016566 | |

The residual RMS in y is 0.00549. Figure 19's mean Ks/Ra of 4.8 is consistent with the reconstructed mean 4.85. This ratio varies because the fit has an intercept. Section 3.5 obtains y from measured fD by inversion. The high R² measures agreement with that inferred quantity.

[Figure 20](https://repository.tudelft.nl/file/File_b094d689-81da-4206-ad83-d5d5a845e82c#page=22) shows **186 new-model circles**. For fM/fD − 1 their mean absolute error is 7.00%, with extremes −19.23% and +20.79%. One circle near (0.04015, 0.04849) exceeds 20% on this denominator. The paper's 20% summary is approximate. Across the three fixed rates the authors report mean, median and maximum within-channel coefficients of variation of 1.6%, 1.1% and 5.8% (§3.5 discussion near Figure 17). Those describe observed variation across rates, separate from model error.

**The missing low end matters.** The Table 5 line crosses zero at x = 0.001604. It gives nonpositive Ks for 24 of 240 Figure 18 marks. I left those invalid. Applying the fully rough expression [1.14 − 2 log₁₀(y)]⁻² to both observed and predicted positive y yields the following check, separate from the circles in Figure 20.

| Figure 18 reconstruction | Valid points | Mean absolute relative error | Beyond 20% |
|---|---:|---:|---:|
| fD ≥ 0.03 | 174 | 7.05% | 1 |
| fD < 0.03 | 42 | 15.46% | 12 |

All 24 invalid points also lie below fD = 0.03. The paper flags declining accuracy there. Why every other omitted mark is absent from Figure 20 is not on file. The weakest part of any joint interpretation is the different definitions of diameter and roughness. Even the nominal OSTI Ra/Dh ratios of 0.00036–0.00091 lie below Gradl's observed x range. The two fits should stay separate.

## Reproduce

Save the next block as verify.py and run `python verify.py` with Python 3. No packages, downloads or input files are needed. The first table prints per-row ratios followed by group means. C, G and NO mean Colebrook, Gnielinski and Norris. The eq suffix denotes recalculation. Error summaries use predicted / observed − 1. Figure coordinates retain extra digits for reproducibility. They do not indicate experimental precision.

```python
from statistics import mean
from math import sqrt, log10, log
# ID Re Pr eps/D f uf fCole Nu uNu NuGN NuNO
data="""B1 88400 1.54 .00730 .0355 .0023 .0350 316.26 8.22 459.97 420.86
B2 155000 1.48 .00730 .0374 .0025 .0346 556.51 9.23 791.18 735.46
B3 251000 1.50 .00730 .0367 .0024 .0345 899.10 19.14 1283.97 1167.04
C1 270000 1.66 .00358 .0319 .0016 .0280 870.02 28.26 1200.00 1211.32
C2 320000 1.67 .00358 .0318 .0016 .0279 1051.78 56.64 1424.60 1433.21
C3 367000 1.57 .00358 .0322 .0016 .0279 1134.40 57.21 1584.51 1581.17
D1 100000 1.48 .00285 .0287 .0017 .0271 328.50 4.58 409.03 396.74
D2 149000 1.52 .00285 .0285 .0017 .0267 446.23 6.04 606.87 587.46
D3 214000 1.53 .00285 .0286 .0017 .0264 638.54 11.73 869.50 840.73"""
def cole(re,e):
    z=7
    for _ in range(24):
        z=-2*log10(e/3.7+2.51*z/re)
    assert abs(z+2*log10(e/3.7+2.51*z/re))<1e-10
    return 1/z**2
def gn(re,pr,f):
    return f/8*(re-1000)*pr/(1+12.7*sqrt(f/8)*(pr**(2/3)-1))
rows={}
print('ID f_C Nu_G Nu_NO uf_rel uNu_rel f_f0 Nu_Nu0 TPF f_Ceq Nu_Geq Ceq_C Geq_G')
for line in data.splitlines():
    i,*v=line.split()
    re,pr,e,f,uf,fc,n,un,g,no=map(float,v)
    f0=cole(re,0)
    n0=gn(re,pr,f0)
    c=cole(re,e)
    rows[i]=(f/fc,n/g,n/no,uf/f,un/n,f/f0,n/n0,n/n0/(f/f0)**(1/3),f/c,n/gn(re,pr,c),c/fc,gn(re,pr,c)/g)
    print(i,*('%7.4f'%a for a in rows[i]))
for k in ['BCD','B','C','D','BC','BD','CD']:
    print(k,*('%7.4f'%mean(t) for t in zip(*(v for i,v in rows.items() if i[0] in k))))

def rmse(v):
    return sqrt(mean(a*a for a in v))
def stats(errors):
    return tuple(round(u,6) for u in (min(errors),max(errors),mean(errors),
                 mean(map(abs,errors)),rmse(errors)))
print('Errors as pred/obs-1, min max mean MAE RMS')
for j in [0,1,2]:
    r=[v[j] for v in rows.values()]
    m=mean(r)
    pred=[mean(w[j] for k,w in rows.items() if k[0]!=i[0]) for i in rows]
    print('ratio',j,'range',min(r),max(r),'fit',m,'RMSE ratio',rmse([a-m for a in r]))
    print('fitted',stats([m/a-1 for a in r]),'held specimen',stats([p/a-1 for p,a in zip(pred,r)]))
for j in [3,4,5,6,7,10,11]:
    vals=[v[j] for v in rows.values()]
    print('index',j,'limits',min(vals),max(vals))
# Optional log fit through (1,1), with measured friction ratio
pairs=[(i[0],log(v[5]),log(v[6])) for i,v in rows.items()]
def exponent(skip=''):
    return sum(x*y for g,x,y in pairs if g!=skip)/sum(x*x for g,x,y in pairs if g!=skip)
print('exponent all, omit B/C/D',*[exponent(k) for k in ['','B','C','D']])
print('held heat with measured f',stats([v[5]**exponent(i[0])/v[6]-1 for i,v in rows.items()]))
# Gradl Figure 18 Ra. Each row has x and six y in units of 1e-7.
fig18="""
65218 609578 628134 643488 627446 613812 628744
86501 705483 727697 747781 720136 715918 726742
69891 647347 655937 680568 644876 645581 660371
78382 654937 657936 681725 652502 642256 661091
69332 647580 645081 671542 639706 655063 660419
81269 626851 638069 660997 629275 627261 641693
66069 637943 648843 660450 631353 626619 643940
65745 667072 573154 595987 573292 566654 582149
65802 460660 459535 471075 427420 433589 445976
63318 365892 335327 355678 334123 336575 342371
40813 219926 225706 231954 226784 223160 225722
72419 585616 599895 632226 602610 596176 604081
67365 522168 546504 569011 527543 532961 554393
55071 448227 468156 477292 435635 443961 460456
48691 306352 310724 321800 298573 298573 306553
49752 298542 299510 314159 294607 294607 301339
48307 228783 236046 240965 240091 234736 232828
13356 19369 19857 19979 20651 19137 18727
20769 38720 39971 40844 37362 37193 37882
34959 144611 153873 162243 118740 130458 145075
16159 37893 26853 23760 39644 30756 26679
14547 26306 25196 25849 34195 30382 27616
20172 28415 28399 29288 38224 32959 30587
19096 30445 31397 36910 35536 34706 34647
27649 102372 113354 118913 88128 97764 105311
27545 107184 118492 124725 89253 99061 110418
19764 41439 40408 38940 41533 41049 40301
13924 21072 20026 18354 25243 23898 21619
26961 90800 94046 97390 88848 91610 93798
22601 68321 70304 71807 68541 68183 68478
18409 45877 44110 41989 52235 48486 45956
34089 196404 206807 217632 181814 191450 201854
20189 52169 50858 49111 56827 53731 51500
27331 77929 87113 88596 78224 82021 84536
14288 28899 25774 22056 42706 34911 29882
30154 98827 100888 102687 96454 96938 99153
22919 62871 54809 54966 53231 53656 54404
17551 41380 39455 37067 47939 43363 41490
21055 48859 48222 46798 48812 48985 48360
29045 99578 103623 105480 102218 98453 100857
"""
# Gradl Figure 20 circles, pairs (fD, fM) in units of 1e-7
fig20="""
784691 726057  843690 865646  808148 757924  813039 813911  808303 754165  795452 832490
802380 731924  820376 729691  687814 730087  620883 712852  503720 539120  769634 774819
728759 740788  679304 653457  575783 604595  569647 612922  511440 601540  430484 484943
381368 405625  387517 404326  286839 282170  366438 397072  333905 335331  295661 248266
482258 476332  307312 291260  348538 401710  376942 434821  325493 340420  301288 308369
377947 422225  796300 726057  857234 865645  813463 757924  814920 813911  806762 754164
802421 832490  809136 731923  762210 729691  687052 730086  597980 712852  509220 539120
778753 774819  744652 740788  693103 653457  579219 604595  570440 612922  517888 601540
440282 484942  394828 405625  401161 404326  284675 282170  370750 397072  337044 335331
292212 248266  491971 476332  304977 291260  361362 401710  379615 434821  312018 340420
300087 308369  382739 422225  805844 726057  869492 865645  828547 757924  829793 813911
823033 754164  816617 832490  816290 731923  776138 729691  694970 730086  613546 712852
514451 539120  799380 774819  759299 740788  699408 653457  588012 604595  581863 612922
522172 601540  448723 484942  401656 405625  408131 404325  281607 282170  374878 397072
339349 335331  287955 248266  501726 476332  301769 291260  363427 401710  381890 434821
312288 340420  297385 308369  385184 422225  795875 726057  852626 865645  806635 757924
811513 813911  803438 754164  796964 832490  798293 731923  762296 729691  664940 730086
597062 712852  510111 539120  780493 774819  732268 740788  670568 653456  569860 604595
566904 612921  521422 601540  401459 484942  362748 405625  364302 404325  287022 282170
363779 397072  334259 335331  307367 248266  468304 476332  315398 291260  348962 401710
373831 434821  309220 340420  301189 308369  381310 422225  787348 726057  850052 865645
807074 757923  805122 813911  812926 754164  795706 832489  795337 731923  757942 729691
669379 730086  598941 712852  506604 539120  776393 774819  735802 740788  676348 653456
569860 604595  566607 612921  516728 601540  414818 484942  375627 405625  376999 404325
286005 282169  367526 397072  333679 335330  300539 248266  477748 476331  310040 291260
354123 401710  374482 434821  309983 340420  301528 308368  376504 422225  796682 726057
856656 865645  816178 757923  816884 813911  816220 754164  804655 832489  806098 731923
768107 729691  677705 730086  603338 712852  509234 539120  781424 774819  749785 740788
687773 653456  575939 604595  571924 612921  515045 601540  430993 484942  385143 405625
391688 404325  284464 282169  370424 397071  334159 335330  295831 248266  487673 476331
306095 291260  357757 401710  377381 434821  311298 340420  300369 308368  379601 422225
"""
xy=[(int(a[0])/1e7,int(y)/1e7) for a in map(str.split,fig18.splitlines()) if a for y in a[1:]]
ab=list(map(int,fig20.split()))
obs=list(zip([a/1e7 for a in ab[::2]],[b/1e7 for b in ab[1::2]]))
assert len(xy)==240 and len(set(x for x,y in xy))==40 and len(obs)==186
def ols(d):
    xm,ym=map(mean,zip(*d))
    slope=sum((x-xm)*(y-ym) for x,y in d)/sum((x-xm)**2 for x,y in d)
    intercept=ym-slope*xm
    resid=[slope*x+intercept-y for x,y in d]
    return slope,intercept,1-sum(v*v for v in resid)/sum((y-ym)**2 for x,y in d),rmse(resid)
print('Fig18 slope intercept R2 RMSE',ols(xy))
print('x and y ranges',[(min(t),max(t)) for t in zip(*xy)])
print('mean Ks/Ra',mean(y/x for x,y in xy))
print('leave one x out, slope/intercept ranges',[(min(t),max(t)) for t in zip(*[
      ols([(u,v) for u,v in xy if u!=x])[:2] for x in sorted(set(k for k,y in xy))])])
def ff(y):
    assert y>0
    return (1.14-2*log10(y))**-2
d=[(ff(y),10.535*x-.0169) for x,y in xy]
print('zero',.0169/10.535,'invalid',sum(c<=0 for f,c in d),'max invalid f',max(f for f,c in d if c<=0))
for name,p in [('Fig18 all valid',[(f,ff(c)) for f,c in d if c>0]),
               ('Fig18 f>=.03',[(f,ff(c)) for f,c in d if c>0 and f>=.03]),
               ('Fig18 f<.03',[(f,ff(c)) for f,c in d if c>0 and f<.03]),
               ('Fig20 circles',obs)]:
    e=[fm/fd-1 for fd,fm in p]
    print(name,len(e),stats(e),'count beyond 20%',sum(abs(a)>.2 for a in e))
    print('highest relative error pair',p[e.index(max(e))])
assert abs(ols(xy)[0]-10.535)<.001 and abs(ols(xy)[2]-.95)<.0001
assert all(a>1 and b<1 for a,b,*_ in rows.values())
```
