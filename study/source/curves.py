"""Draw both model scales from their CSV tables."""
import csv,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent.parent
geometry=hashlib.sha256((root/'source/geometry.json').read_bytes()).hexdigest()
def read(f):
 rows=list(csv.DictReader((root/f).open()))
 assert all(r['geometry']==geometry for r in rows)
 return rows
cuts=read('breaking.csv')
skins=read('fixed-skin.csv')
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1160" width="1200" height="1160" style="background:#0b1116;font-family:system-ui,sans-serif"><title>The last branch | Three finishes</title><metadata>'+geometry+'</metadata><rect width="100%" height="100%" fill="#0b1116"/>']
white,dim,orange,ice,grey='#f3f1e7','#aab9c0','#f6a467','#63e2d4','#c0c3d0'
def text(x,y,t,size=16,c=white,anchor='start'):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{anchor}">{t}</text>')
def path(points,c,w=1,dash='',alpha=1,fill='none'):
 pts=' '.join('%.2f,%.2f'%p for p in points)
 s.append(f'<polyline fill="{fill}" points="{pts}" opacity="{alpha}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}" stroke-linejoin="round"/>')
s.append('<a href="https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26">')
text(49,42,'Most engines are bolted together  /  Engine Teams',16,dim)
s.append('</a>')
text(47,103,'Which two tips are left?',44)
text(50,145,'Read from 32 open ends on the left to one on the right. The last few cuts have more room on this log scale.',18,dim)
for i,(key,col) in enumerate([('0.5 µm',ice),('3.125 µm',orange),('50 µm',grey)]):
 x=50+i*155;path([(x,187),(x+35,187)],col,4);text(x+45,193,key)
text(555,193,'Solid = coolest choice     Dashed = hottest     Shading = model range',16,dim)
from math import log2
for k,model in enumerate(['anchored','raw']):
 x0=103+571*k
 text(x0,245,['Starting at the parent estimate','Direct calculation'][k],23)
 for j,title in enumerate(['Hottest copper  /  K','Methane  /  kg per second','Intact copper by grain  /  K']):
  y0=[292,551,801][j];h=175;w=465
  text(x0,y0-9,title,16,dim)
  x=lambda n:x0+w*(1-log2(n)/5)
  ymin,ymax,ticks=(3,10,[4,6,8,10]) if j==1 else (800,1600,[800,1000,1200,1400,1600])
  y=lambda v:y0+h-h*(v-ymin)/(ymax-ymin)
  for t in ticks:
   path([(x0,y(t)),(x0+w,y(t))],'#bc725e' if t==1000 else '#2b3941')
   text(x0-11,y(t)+5,str(t),15,dim,'end')
  if j<2:
   for n in [32,16,8,4,2,1]:text(x(n),y0+h+22,str(n),14,dim,'middle')
   for grain,c in [('50',grey),('0.5',ice),('3.125',orange)]:
    group=[r for r in cuts if r['adjustment']==model and r['grain_um']==grain]
    low,high=group[::2],group[1::2]
    def points(rows,field):return [(x(int(r['open_tips'])),y(float(r[field]))) for r in rows]
    if j==0:path(points(low,'band_low_K')+points(high,'band_high_K')[::-1],c,0,'',.095,c)
    field=['peak_K','mass_kg_s'][j]
    path(points(low,field),c,2.75);path(points(high,field),c,2,'6 4')
  else:
   rows=[r for r in skins if r['adjustment']==model]
   def points(field):return [(x0+i*w/7,y(float(r[field]))) for i,r in enumerate(rows)]
   path(points('band_low_K')+points('band_high_K')[::-1],ice,0,'',.13,ice)
   path(points('peak_K'),white,2.5)
   for r,(X,Y) in zip(rows,points('peak_K')):
    color=grey if r['all_band_cases_in_domain']=='false' else orange
    s.append(f'<circle r="5" cx="{X}" cy="{Y}" fill="{color}"/>')
    text(X,y0+h+23,'%.3g'%float(r['grain_um']),14,dim,'middle')
   text(x0+w,y0+h+46,'µm',15,dim,'end')
text(49,1062,'Middle counts show sampled extremes. All two-tip and one-tip choices were checked. The fine lines can coincide.',17)
text(49,1094,'Grey samples include extrapolation. All 50 µm results and some severe cuts exceed the model range. See CSV flags.',16,dim)
text(49,1125,'The shading covers the selected heat, fork and final branch scenarios. It excludes uncertainty in the baseline.',16,dim)
s.append('</svg>')
(root/'curves.svg').write_text('\n'.join(s))
