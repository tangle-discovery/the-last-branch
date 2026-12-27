import csv,math,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent.parent
assert hashlib.sha256((root/'frozen.md').read_bytes()).hexdigest()=='77b924a6cb7d808ad25d40073cd93a76335a450279ed50fc75f73d2ee630584a'
def predict(Re,Pr,e):
 def F(k):
  x=6
  for _ in range(20):x=-2*math.log10(k/3.7+2.51*x/Re)
  return x**-2
 s=F(0);f=F(e)
 return f,s/8*(Re-1000)*Pr/(1+12.7*math.sqrt(s/8)*(Pr**(2/3)-1))*(f/s)**.4092585190571006
with open(root/'blind-predictions.csv','w') as out:
 w=csv.writer(out);w.writerow(['case','x','central','low','high','allowance_rel'])
 for i,arr in enumerate([[29300,43400,57400,71500,86000,100100,113800,127400,140800,152900,165100,176500,187200,197100],[56200,70300,84100,97500,110900,123600,135500,146700,156900,167000,175400]]):
  for R in arr:
   y=predict(R,.657,20e-6/.0263)[i]
   b=[.25,.30][i];w.writerow([['He Darcy','He Nu'][i],R,y,y*(1-b),y*(1+b),[.15,.2][i]])
 for j in range(101):
  x=j/100
  for name,y,b in [('tee side',1-.8*x+1.1*x*x,.2),('tee straight',.4*x*x,.05)]:w.writerow([name,x,y,y-b,y+b,.15])
import CoolProp.CoolProp as cp
with open(root/'blind-predictions.csv','a') as out:
 writer=csv.writer(out)
 for label,T in [('CP',800),('TV',900),('MV',800)]:
  y=round(.5*(.4/(17e-6*(T-160)))**(1/.55))
  writer.writerow([label,'cycles',y,y/4,y*4,'factor 2'])
 for i,(w,d,M,T,P,q) in enumerate([[1.2,2,20.1,138.6,84.6,14.5],[.8,2.8,15,139.5,84.5,13.3],[.3,9,11,139.1,82.9,11.4],[.5,4.6,11.3,139.8,83.5,16]]):
  w*=.001;d*=.001;M*=.001;P*=1e5;q*=1e6
  state=cp.AbstractState('HEOS','Methane');state.update(cp.PT_INPUTS,P,T)
  H=state.hmass();D=2*w*d/(w+d);G=M/(w*d);b=w+.0014;P0=P
  for j in range(100):
   state.update(cp.HmassP_INPUTS,H,P);rho=state.rhomass()
   f,Nu=predict(G*D/state.viscosity(),state.Prandtl(),.5e-6/D)
   h=Nu*state.conductivity()/D;md=d*math.sqrt(2*h/(350*(b-w)))
   wall=state.T()+q*(.0011/350+b/(h*(w+2*d*math.tanh(md)/md)))
   if j*2 in (52,84,118,152):
    writer.writerow(['S%d wall'%(i+1),j*2,wall,wall-90,wall+90,'25 K'])
   H+=q*b*.002/M;state.update(cp.HmassP_INPUTS,H,P)
   P-=f*.002*G**2/(2*D*rho)+G**2*(1/state.rhomass()-1/rho)
  y=(P0-P)*1e-5
  writer.writerow(['S%d drop'%(i+1),'bar',y,.65*y,1.35*y,.10])
