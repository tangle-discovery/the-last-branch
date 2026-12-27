"""Read publicly embedded quarter-mm geometry. Does not execute scripts from the page."""
from pathlib import Path
import json,zlib,base64,numpy as np,sys,hashlib,urllib.request
url='https://disco-media.tangle.tools/media/2c7379ed53ab96945c5031475aa7e086fda5d9416d53231c85d0c3d242d8001b.html?rules=3'
def read(file):
 raw=Path(file).read_bytes() if file else urllib.request.urlopen(url).read()
 engine=json.JSONDecoder().raw_decode(raw.decode().split('window.ENGINE=')[1])[0]
 p=engine['pack']
 def unpack(x):return zlib.decompress(base64.b64decode(x),-15)
 w=json.loads(unpack(engine['words']))
 return expand(p),w,p
def expand(p):
 def unpack(x):return zlib.decompress(base64.b64decode(x),-15)
 b={k:unpack(x) for k,x in p['bin'].items()}
 def signed(a):return (a>>1)^-(a&1)
 def vec(name):return signed(np.frombuffer(b[name],dtype='u1').reshape(4,-1).T.copy().view('<i4').ravel())
 T=vec('inst').reshape(12,-1).T.cumsum(0)*np.array([1/16384]*9+[.05]*3)
 a=np.frombuffer(b['lo'],'u1').astype('i4')+256*np.frombuffer(b['hi'],'u1').astype('i4')
 coords=signed(a).reshape(-1,3)
 mesh=[];idx=iter(b['idx']);s=0
 for n,m,c in vec('mesh').reshape(-1,3):
  xyz=coords[s:s+n].cumsum(0)*p['step'];s+=n
  f=np.empty(m*3,'i4');head=0
  for j in range(len(f)):
   d=next(idx);v=d&127;shift=7
   while d>=128:
    d=next(idx);v|=(d&127)<<shift;shift+=7
   f[j]=head-v;head+=v==0
  assert f.min()>=0 and f.max()<n
  mesh.append((xyz,f.reshape(-1,3)))
 pos=[];tri=[];part=[];mat=[];start=0
 for t,m,k in zip(T,vec('use'),vec('part')):
  X,I=mesh[m];A=t[:9].reshape(3,3);P=X@A+t[9:]
  pos.append(P);tri.append((I if np.linalg.det(A)>0 else I[:,::-1])+start)
  part.extend([k]*len(I));mat.extend([b['matOf'][m]]*len(I));start+=len(P)
 return dict(xyz=np.vstack(pos).astype('f'),tri=np.vstack(tri).astype('i'),part=np.array(part,'i'),mat=np.array(mat,'i'))
if __name__=='__main__':
 a,w,p=read(sys.argv[1] if len(sys.argv)>1 else '')
 print(a['xyz'].shape,a['tri'].shape,a['xyz'].min(0),a['xyz'].max(0),np.unique(a['part']).shape)
 for k in ['gr','groups','fn','ex','base','at']:print(k,str(w[k])[:300])
 np.savez('engine.npz',**a)
