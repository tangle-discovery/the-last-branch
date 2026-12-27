"""Open cut test. Synthetic pressure graph only. Requires verify.py and geometry.json."""
from pathlib import Path
from math import cos,sin,pi,sqrt
from hashlib import sha256
import sys, json, subprocess, time, resource
from verify import run
g=Path('geometry.json').read_bytes()
digest=sha256(g).hexdigest()
if digest!='11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b':
    raise ValueError('geometry changed')
G=json.loads(g)
assert G['unit']=='mm' and G['lip']==G['z'][0]
R=G['r'][0]
a=G['ring']/2
z=G['lip']
N=32
# Two opposite Dirichlet nodes on a closed loop of equal linear resistances.
p=[0.]*N
p[0]=.16
for _ in range(5000):
    for i in range(N):
        if i not in (0,16):
            p[i]=(p[i-1]+p[(i+1)%N])/2
assert max(abs(2*p[i]-p[i-1]-p[(i+1)%N]) for i in range(N) if i not in (0,16))<1e-12
lo,hi=4,6
print(digest,p,flush=True)
def arc(name,m,steps,mode='total'):
    assert mode in ('total','static','failed','damped')
    case=Path(name)
    # Use identical solver setup and turbulence to the annulus.
    import verify
    base=Path('sector')
    import shutil
    case.mkdir()
    for d in ['system','0','constant']:
        shutil.copytree(base/d,case/d,ignore=shutil.ignore_patterns('polyMesh'))
    (case/'geometry.sha256').write_text(digest+'\n')
    (case/'ringGraph.json').write_text(json.dumps(p))
    cd=case/'system/controlDict'
    cd.write_text(cd.read_text().split('functions')[0].replace('endTime 300;',f'endTime {steps};').replace('writeInterval 150;',f'writeInterval {steps//2};'))
    for f in (case/'0').iterdir():
        s=f.read_text().replace('left { type cyclic; }','').replace('right { type cyclic; }','')
        s=s.replace('totalPressure; p0 uniform 0.6; value uniform 0.1',f'totalPressure; p0 uniform {p[lo]:.12g}; value uniform 0.1')
        s=s.replace('out0 { type fixedValue; value uniform 0.0;',f'out0 {{ type fixedValue; value uniform {p[hi]:.12g};')
        s=s.replace('(0 0 1)','(-0.038 0.19 0)')
        if mode!='total':
            s=s.replace('totalPressure; p0 uniform 0.12; value uniform 0.1;', 'fixedValue; value uniform 0.12;')
        if mode=='static':
            s=s.replace('inlet { type pressureInletOutletVelocity;', 'inlet { type pressureInletUniformVelocity;')
        if mode=='failed':
            s=s.replace('(-0.038 0.19 0)','(-0.19 0.96 0)')
        f.write_text(s)
    if mode=='damped':
        fv=case/'system/fvSolution'
        fv.write_text(fv.read_text().replace('p 0.3;','p 0.15;').replace('U 0.7;','U 0.45;'))
    assert 'value uniform 0.1;' in (case/'0/p').read_text()
    def xyz(i,j,rad):
        u=pi*(j/2-3/4)
        t=i*pi/32
        r=R+rad*cos(u)
        return f'({r*cos(t):.14g} {r*sin(t):.14g} {z-rad*sin(u):.14g})'
    def face(ids): return '('+' '.join(map(str,ids))+')'
    vertices,edges,blocks,wall,ins,outs=[],[],[],[],[],[]
    for i in range(5):
        for j in range(8):
            rad=a*(.55 if j<4 else 1)
            vertices.append(xyz(i,j,rad))
            k=i*8+j
            if i!=4: edges.append(f'arc {k} {k+8} '+xyz(i+.5,j,rad))
            if j>=4: edges.append(f'arc {k} {8*i+4+(j+1)%4} '+xyz(i,j+.5,a))
    for i in range(4):
        for j in range(5):
            b=(j+1)%4
            q=[0,1,2,3] if j==4 else [j,4+j,4+b,b]
            q=[v+8*i for v in q]
            h=[v+8 for v in q]
            if i==0: ins.append(face(q[::-1]))
            if i==3: outs.append(face(h))
            if j<4: wall.append(face([q[1],q[2],h[2],h[1]]))
            blocks.append('hex '+face(q+h)+f' ({(6 if j==4 else 4)*m} {6*m} {(8 if m in (6,9) else 6)*m}) simpleGrading (1 1 1)')
    patches=[k+' { type '+t+'; faces ('+' '.join(v)+'); }' for k,t,v in [('walls','wall',wall),('inlet','patch',ins),('out0','patch',outs)]]
    f=case/'system/blockMeshDict'
    f.write_text(f.read_text().split('scale 1;')[0]+'scale 0.001;\n'+''.join(k+'\n(\n'+'\n'.join(v)+'\n);\n' for k,v in [('vertices',vertices),('blocks',blocks),('edges',edges),('boundary',patches)]))
    for cmd in ['blockMesh','checkMesh','simpleFoam']:
        start=time.monotonic()
        log=case/('log.'+cmd)
        with log.open('w') as f:
            subprocess.run([cmd,'-case',name],stdout=f,stderr=subprocess.STDOUT,check=True)
        print(cmd,time.monotonic()-start,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,flush=True)
        if cmd=='checkMesh': assert 'Mesh OK.' in log.read_text()
if __name__=='__main__':
    arc(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),*sys.argv[4:])
