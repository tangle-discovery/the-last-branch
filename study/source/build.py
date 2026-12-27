from pathlib import Path
import os,json,hashlib,subprocess
os.chdir(Path(__file__).resolve().parent)
def read(f): return Path(f).read_text()
H=hashlib.sha256(Path('geometry.json').read_bytes()).hexdigest()
js='const g='+read('geometry.json')+';\n'
for name,f in [('assembly','assembly'),('table','table'),('model','thermal-map'),('threshold','sign-threshold')]:
 data=json.loads(read(('' if f=='assembly' else '../')+f+'.json'))
 if data['geometry']!=H: raise ValueError('Geometry hash mismatch '+f)
 js+='const '+name+'='+json.dumps(data,separators=(',',':'))+';\n'
for f in ['shape','network','evaluate','thermal-map','contrasts','render','app']:
 s=read(f+'.js').split("if(typeof module")[0].replace("require('./shape.js').tree", 'tree').replace("require('./network.js')",'network')
 js+='\n'.join(line for line in s.splitlines() if not line.startswith("if(typeof module"))+'\n'
bundle=subprocess.run(['npx','--no-install','esbuild','--loader=js','--bundle','--minify','--format=iife','--legal-comments=none'],input=js,text=True,check=True,stdout=subprocess.PIPE).stdout
licenseFile=next(p/'node_modules/three/LICENSE' for p in [Path.cwd(),*Path.cwd().parents] if (p/'node_modules/three/LICENSE').exists())
page=read('page.html').replace('/*BUNDLE*/',bundle.replace('</script','<\\/script')+'\n/*'+licenseFile.read_text()+'*/')
assert len(page.encode())<7*1024*1024
Path('../index.html').write_text(page)
