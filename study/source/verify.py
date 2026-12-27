"""Verify the archived result. Deliberately reject changed study files."""
import json,csv,hashlib,re,sys
from pathlib import Path
r=Path(__file__).resolve().parent.parent
def read(p):return (r/p).read_bytes()
def digest(p):return hashlib.sha256(read(p)).hexdigest()
def data(p):return json.loads(read(p))
def check(condition,item):
 if not condition:raise ValueError(item)
g=digest('source/geometry.json')
check(digest('frozen.md')==read('prediction-hash.md').decode().split()[0],'Frozen hash')
for path in ['source/assembly','thermal-design','thermal-cases','thermal-map','thermal-scores','thermal-checks','network-checks','display-check','table','sign-threshold','contrast-check','verification','solids','crossover']:
 check(data(path+'.json')['geometry']==g,path)
for f in ['cycle','first-design','redrawn','redraw-checks','first-checks','contour']:
 check(data(f+'.json')['source_geometry']==g,f)
for f in ['breaking','contrast','fixed-skin','power','redraw']:
 for r0 in csv.DictReader(read(f+'.csv').decode().splitlines()):
  check(r0.get('source_geometry',r0['geometry'])==g,f)
for name in ['closed','sixteen']:
 case=data('source/sector/'+name+'.json')
 for p,h in case['hashes'].items():check(digest(p if p=='table.json' else 'source/'+p)==h,p)
check(data('redrawn.json')['geometry']==data('redraw-checks.json')['geometry']==data('solids.json')['sectors'][1]['geometry'],'Redraw mismatch')
check(len(list(csv.DictReader(read('contrast.csv').decode().splitlines())))==80,'Contrasts')
for c in data('contrast-check.json')['checks']:
 check(abs(c['page_minus_finest_K'])<.5 and all(m['delta_K']*c['page_delta_K']>0 and not m['outside'] for m in c['meshes']),'Paired difference check')
check(data('display-check.json')['tests']==384,'Rows')
html=read('index.html')
check(len(html)<=7*1024**2 and g.encode() in html and b'fetch(' not in html and html.count(b'<script>')==1,'Page size, geometry or network')
records=data('records.json')
check(len(records)==12,'Gate count')
for item in records:
 for p,h in item['hashes'].items():check(h==digest(p),p)
check([p['id'] for p in data('ports.json')]==['ch4_in','ring_feed','ch4_out','cooled_strip','network_solver'],'SI ports')
if (r/'haul.json').exists():
 h=data('haul.json')
 for item in [h['start']]+h['goods']+h['also']+h['breaks']:
  check((r/item['path']).exists(),item['path'])
 check((r/h['start']['poster']).exists(),'Poster')
print('File audit passed. A file audit does not validate a model.')
