# Calibration record

The sign in [OSTI Figure 5](https://www.osti.gov/servlets/purl/1819281#page=22) decided which account to trust. I matched the spots against the rows and used measured divided by predicted throughout the correction fits. In the verification output error reverses this order so the denominator is the observation.

* Searle et al., DOE/NETL-2021/2655, [public report](https://www.osti.gov/servlets/purl/1819281), SHA-256 d1e1cd722a0a6f8c00f02af32000430a0e6b02161d6e7f83cafc4f6546ee6a26. PDF pages 22–25, 29 inspected. Table 5 supplies ID, Re, Pr, relative roughness, Darcy f, calculated f, Nu, GN and NO. A1 supplies uf and uNu and cross-checks measurements. Table 1 supplies B, C and D hydraulic diameters in mm (4.98, 6.63, 5.59) and longitudinal Ra in mm (0.00454, 0.00297, 0.00199). Table 2 gives longitudinal standard deviations 0.82, 0.61 and 0.73 µm across seven profiles per specimen. The sentence below Table 2 interchanges B and C sizes. The Table 1 pairing matches 8 Ra/Dh in Table 5. Section 2.3 describes the 95% convention. Eqs. 4–5 and the text below Figure 6 define the smooth reference. Equation 6 motivated the separate descriptive log fit. The fitted exponent is my estimate.
* Gradl et al., [TU Delft public PDF](https://repository.tudelft.nl/file/File_b094d689-81da-4206-ad83-d5d5a845e82c), SHA-256 2d511e66eb58d3c39498ccef1be72b313a326c32252c3d64ee4f677e09f0fab4. This copy has a cover. PDF pages 14, 16, 18–22 supply Eqs. 8, 9, 11, 18, discussion around Figs. 13–20 and Table 5. Water and six runs are in §2.3. I read the exponent −2 as applying to the full bracket in Eqs. 11 and 18. This interpretation reproduces the Figure 20 high relative error pair independently from Figure 18. The 0.03 split comes from §3.6. Its later reference to 0.3 is inconsistent with the displayed range.
* The reported point counts are counts of drawn marks. The raw records, full uncertainty covariance and channel identities keyed to the plot marks are not on file. Equal row weights, specimen omission, grouping by repeated horizontal positions, and rounding to the nearest 0.0000001 are analyst choices. All statistics in calibrate.md follow from the embedded script except where attributed to the papers. I ran the extracted block with Python. No project sizes were used or guessed.

## Plot reading record

I inspected both rendered panels. Coordinates below are in PDF points from the upper left of the TU Delft pages. For Figure 18 I used the x ticks at 0.001 and 0.009, the y ticks at 0 and 0.07. For Figure 20 both axes go from 0.02 to 0.09. The first circle is the legend symbol inside the box at the upper left. Excluding the entire legend rectangle gives the same result. The following optional extraction check uses PyMuPDF and a local copy named gradl.pdf. The main analysis needs neither.

```python
import fitz
doc=fitz.open('gradl.pdf')
for pg in (20,22):
    pts=[]
    for a in doc[pg-1].get_drawings():
        r=a['rect']
        X,Y=(r.x0+r.x1)/2,(r.y0+r.y1)/2
        if a['type']!='fs':
            continue
        if pg==20 and X<290 and Y<257 and round(r.width,1)==2.8:
            x=.001+.008*(X-97.831)/(288.782-97.831)
            y=.07*(256.034-Y)/(256.034-78.131)
        elif pg==22 and X<284 and Y<273 and round(r.width,1)==5.8:
            if 76<X<228.1 and 66<Y<104.5:
                continue
            x=.02+.07*(X-67.022)/215.105
            y=.02+.07*(272.371-Y)/215.105
        else:
            continue
        pts.append((round(x*1e7),round(y*1e7)))
    assert len(pts)==(240 if pg==20 else 186)
    if pg==20:
        for i in range(40):
            row=pts[i::40]
            assert len(set(k for k,y in row))==1
            print(row[0][0],*(y for x,y in row))
    else:
        for x,y in pts:
            print(x,y)
```
