"""Read written OpenFOAM ASCII fields, not only solver messages."""
from pathlib import Path
from math import pi, cos, sqrt, isfinite, fsum
import json,re,sys

def patch(case,t,field,key):
    s=(case/str(t)/field).read_text().split('boundaryField',1)[1]
    body=re.search(r'\b'+key+r'\s*\{([^}]+)\}',s)[1]
    m=re.search(r'List<scalar>\s+(\d+)\s*\((.*?)\)',body,re.S)
    q=list(map(float,m[2].split()))
    assert len(q)==int(m[1]) and all(map(isfinite,q))
    return q
def audit(name):
    c=Path(name)
    mesh=(c/'log.checkMesh').read_text()
    assert 'Mesh OK.' in mesh
    cells=int(re.search(r'cells:\s+(\d+)',mesh)[1])
    log=(c/'log.simpleFoam').read_text()
    assert 'Selecting RAS turbulence model kOmegaSST' in log and log.rstrip().endswith('End')
    last=log.rsplit('\nTime = ',1)[1]
    t=int(last.split()[0])
    res={k:float(v) for k,v in re.findall(r'Solving for (\w+), Initial residual = ([^,]+),',last)}
    assert set(res)==set('Ux Uy Uz p omega k'.split()) and all(map(isfinite,res.values()))
    N=len(re.findall(r'\bout\d+\s*\{',(c/str(t)/'phi').read_text()))
    m=round((cells/(768*N))**(1/3))
    assert cells==768*N*m**3
    def outlets(t):
        return [fsum(patch(c,t,'phi','out'+str(i))) for i in range(N)]
    q=outlets(t)
    prev=outlets(t//2)
    iq=patch(c,t,'phi','inlet')
    assert max(iq)<0 and min(q)>0
    # Wall-function estimate using nominal half spacing and kqR boundary values.
    y=[.09**.25*sqrt(k)*.00125/m/1e-6 for k in patch(c,t,'k','walls')]
    return dict(cells=cells,steps=t,CPU_s=float(re.search(r'ExecutionTime = (\S+)',last)[1]),
        residual=res,balance=abs(fsum(iq)+fsum(q))/abs(fsum(iq)),
        maxOutletDrift=max(abs(a/b-1) for a,b in zip(prev,q)),
        inlet=-fsum(iq),outlet=fsum(q),Q=q,yProxy=[min(y),max(y)])
if __name__=='__main__':
    d={s:audit(s) for s in sys.argv[1:]}
    print(json.dumps(d,indent=2))
    if set(('sector','ring','wave','fine','peak','trough'))<=set(d):
        print('16x sector / ring - 1',16*d['sector']['outlet']/d['ring']['outlet']-1)
        print('fine / sector - 1',d['fine']['outlet']/d['sector']['outlet']-1)
        print('wave / ring - 1',d['wave']['outlet']/d['ring']['outlet']-1)
        for s,i in [('peak',0),('trough',8)]:
            print(s,'/ wave patch - 1',d[s]['outlet']/d['wave']['Q'][i]-1)
