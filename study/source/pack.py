import base64,zlib,numpy as np,sys,json,hashlib
from pathlib import Path
from parent import read
from cast import classify
def pack(x):
 return base64.b64encode(zlib.compress(np.asarray(x).tobytes(),9)).decode()
def main():
 a,w,p=read(sys.argv[1] if len(sys.argv)>1 else '')
 ids,pr=classify(a)
 path=Path(__file__).resolve().parent
 parent_sha=hashlib.sha256(a['xyz'].tobytes()+a['tri'].tobytes()).hexdigest()
 g=hashlib.sha256((path/'geometry.json').read_bytes()).hexdigest()
 from shade import ambient
 p.update(occlusion=pack(ambient(a)),orders=w['at'],travel=w['ex'],system=w['gr'],branch=pack(ids),profile=pr.round(3).tolist(),geometry=g,parent=parent_sha)
 (path/'assembly.json').write_text(json.dumps(p,separators=(',',':')))
 print('bytes',len(json.dumps(p)),parent_sha)
if __name__=='__main__': main()
