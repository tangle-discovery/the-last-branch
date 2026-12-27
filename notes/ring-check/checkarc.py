from audit import patch,Path,re,fsum,pi,sys,json
for name in sys.argv[1:]:
    c=Path(name)
    s=(c/'log.checkMesh').read_text()
    assert 'Mesh OK.' in s
    n=int(re.search(r'cells:\s+(\d+)',s)[1])
    V=float(re.search(r'Total volume = ([^ ]+)',s)[1].rstrip('.'))
    v0=pi*(.0086)**2*.2*pi/8
    log=(c/'log.simpleFoam').read_text()
    assert 'Selecting RAS turbulence model kOmegaSST' in log and log.rstrip().endswith('End')
    last=log.rsplit('\nTime = ',1)[1]
    t=int(last.split()[0])
    res={k:float(v) for k,v in re.findall(r'Solving for (\w+), Initial residual = ([^,]+),',last)}
    assert set(res)==set('Ux Uy Uz p omega k'.split())
    qi=patch(c,t,'phi','inlet')
    qo=patch(c,t,'phi','out0')
    Q=fsum(qo)
    print(name,json.dumps(dict(cells=n,steps=t,dV=V/v0-1,
      pResidual=res['p'],maxResidual=max(res.values()),inflow=-fsum(qi),outflow=Q,
      balance=abs(fsum(qi)+Q)/abs(fsum(qi)),drift=fsum(patch(c,t//2,'phi','out0'))/Q-1,
      reverseIn=sum(x>0 for x in qi),reverseOut=sum(x<0 for x in qo),
      CPU_s=float(re.search(r'ExecutionTime = (\S+)',last)[1]))))
