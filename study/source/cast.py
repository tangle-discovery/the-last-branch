"""Re-index two regions of the public casting by hydraulic limb.
Cuts remove the exposed raised portions, leaving a reconstructed under-surface.
"""
import numpy as np
from pathlib import Path
def classify(a):
 tri=a['tri'];xyz=a['xyz'];part=a['part']
 mask=np.isin(part,[2216,2217]); v=xyz[tri[mask]].mean(1)
 z=-v[:,2];angle=np.arctan2(v[:,1],v[:,0])
 # At 0 deg the first two children flank x+, with terminal centres at ±5.625 degrees.
 k=np.searchsorted([122,218,297,367],z)+1
 idx=np.floor(((angle+np.pi/2)%(2*np.pi))*2**k/(2*np.pi)).astype(int)
 ids=2**k+idx
 # Radial envelope from the nickel model. Exclude the separate lip plenum.
 profile=[]
 for h in np.arange(34,448,2):
  q=v[np.abs(z-h)<1.3]
  if len(q):profile.append([h,np.percentile(np.linalg.norm(q[:,:2],axis=1),3)])
 from scipy.signal import savgol_filter
 profile=np.array(profile)
 profile[:,1]=savgol_filter(profile[:,1],15,2)
 r=np.interp(z,*profile.T)
 ids[(np.linalg.norm(v[:,:2],axis=1)<r+4.2)|(z>=438)]=0
 out=np.zeros(len(tri),'u1');out[mask]=ids
 return out,profile
def bell(a,tip=30):
 ids,pr=classify(a)
 # Keep the branches above the final forks in the casting. Only their ends break.
 keep=np.isin(a['part'],[2216,2217]) & ((ids<32)|(ids==32+tip))
 xyz=a['xyz']
 f=a['tri']; zz=-xyz[f,2].mean(1)
 keep &= (zz<367)|(zz>438)|(ids==32+tip)
 tri=f[keep]
 # Close exposed areas with a replacement shell and add granular fracture stubs.
 from trimesh.creation import revolve
 from trimesh import Trimesh
 import trimesh
 parts=[Trimesh(xyz,tri,process=False)]
 p=pr[(pr[:,0]>=358)&(pr[:,0]<=444)]
 xy=np.column_stack([np.polyval(np.polyfit(p[:,0],p[:,1],2),p[:,0])+5.3,-p[:,0]])[::-1]
 parts.append(revolve(np.vstack([xy,xy[::-1]-[3,0],xy[0]]),sections=256))
 for i in range(32):
  if i==tip:continue
  for h in (368,438):
   angle=-np.pi/2+(i+.5)*np.pi/16 if h>400 else -np.pi/2+(i//2+.5)*np.pi/8+(i%2-.5)*.065
   r=np.interp(h,*pr.T)+11
   x,y=r*np.cos(angle),r*np.sin(angle)
   m=trimesh.creation.annulus(5.9,8.3,height=6,sections=35)
   m.vertices[:,2]+=np.sin(m.vertices[:,0]*17+m.vertices[:,1]*41+.2*i)*.65
   m.apply_translation([x,y,-h]);parts.append(m)
 mesh=trimesh.util.concatenate(parts)
 mesh.remove_unreferenced_vertices()
 return dict(xyz=mesh.vertices.astype('f'),tri=mesh.faces.astype('i'),part=np.full(len(mesh.faces),2216,'i'),mat=np.full(len(mesh.faces),52,'i'))
if __name__=='__main__':
 a=dict(np.load('review/engine.npz'));print(classify(a)[1][::10]);np.savez('review/bell.npz',**bell(a))
