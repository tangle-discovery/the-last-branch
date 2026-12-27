import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def ambient(a,n=20):
 v=a['xyz']; f=a['tri'];N=len(v)
 b=v[f];c=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);norm=np.zeros_like(v)
 for j in range(3):np.add.at(norm,f[:,j],c)
 norm/=np.maximum(1.e-8,np.linalg.norm(norm,axis=1,keepdims=True))
 scene=EmbreeScene();model=TriangleMesh(scene,v,f)
 origin=v+norm*.22;score=np.zeros(N)
 rng=np.random.default_rng(702)
 for i in range(n):
  direction=rng.standard_normal((N,3),dtype='f')
  direction/=np.linalg.norm(direction,axis=1,keepdims=True)
  direction+=norm;direction/=np.maximum(np.linalg.norm(direction,axis=1,keepdims=True),1e-6)
  dist=scene.run(origin,direction,query='DISTANCE')
  score+=np.clip(dist/90,0,1)**.65
 return np.round((.115+.885*score/n)*255).astype('u1')
if __name__=='__main__':
 import sys
 a=dict(np.load(sys.argv[1]))
 np.save('review/ao.npy',ambient(a))
