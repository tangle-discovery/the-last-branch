// Reduced solution. All SI internally. Inputs use units from geometry.json.
function thermalMap(g,model,share,ks,depth=1,heat=1,exponent=model.exponent){
  const {PI,log,log10,sqrt,tanh,hypot,floor}=Math
  const w=g.width*.001,t=g.wall*.001,r0=g.r[g.z.indexOf(0)]*.001,k=model.conductivity,M=g.mass*share
  if(!(share>0&&ks>=0&&depth>0&&heat>0)) throw Error('Invalid section inputs')
  const sections=[]
  let H=0,prev,loss=0,peak=0,extrapolated=share<.5||share>1.05||ks<.5||ks>50||depth<.8||depth>1.8||heat<.8||heat>1.2+1e-12
  for (const {z,r,d,N,coef} of model.stations){
    const B=2*PI*r/N,b=B-w,D=d*depth,diam=2*w*D/(w+D),G=M/(N*w*D),
          q=g.heat*1e6*heat*(r0/r)**1.8,qp=q*2*PI*r,ds=prev?hypot((z-prev.z)*.001,r-prev.r):0
    if(prev) H+=.5*(qp+prev.qp)*ds/M
    const index=H/model.step,j=floor(index),alpha=index-j
    if(j<0||j>=model.props.length-1) throw Error('Methane property table exceeded')
    const [bulk,rho,mu,Pr,kg]=model.props[j].map((v,l)=>v+(model.props[j+1][l]-v)*alpha)
    if(bulk>625)extrapolated=true
    const Re=G*diam/mu
    function f(e){
      let x=-1.8*log10((e/3.7)**1.11+6.9/Re)
      for(let i=0;i<9;i++)x=-2*log10(e/3.7+2.51*x/Re)
      return x**-2
    }
    const fs=f(0),fr=f(ks*1e-6/diam),
          Nu=fs/8*(Re-1000)*Pr/(1+12.7*sqrt(fs/8)*(Pr**(2/3)-1))*(fr/fs)**exponent,
          h=Nu*kg/diam,m=sqrt(2*h/(k*b)),fin=t/k+B/(h*(w+2*tanh(m*D)/m)),
          x=log(h/1e5),y=log(depth)
    let poly=0,l=0
    for(let a=0;a<5;a++) for(let v=0;v<5-a;v++)poly+=coef[l++]*x**a*y**v
    const wall=bulk+q*(fin+1e-6*poly),dp=fr*G*G/(2*rho*diam)
    if(prev)loss+=(.5*(dp+prev.dp)*ds+.5*(G*G+prev.G**2)*(1/rho-1/prev.rho))*1e-5
    prev={z,r,qp,dp,G,rho}
    peak=Math.max(peak,wall)
    sections.push({z,r:r*1000,depth:D*1000,count:N,bulk,wall,p:g.supply-loss,h,q})
  }
  return {geometry:model.geometry,peak,loss,sections,extrapolated}
}
if(typeof module!=='undefined')module.exports={thermalMap}
