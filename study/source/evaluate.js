/* Shared pressure and temperature evaluation. A column of tabulated shares
 * is interpolated by a shape-preserving cubic with analytic derivative
 * and primitive. The hydraulic solve uses the latter two directly. */
function jacketCurve(xs,ys) {
  const n=xs.length;
  if(n!==ys.length||n<3||!(xs[0]>0))throw Error('Invalid jacket data');
  const h=[],sec=[],m=[],coeff=[],area=[xs[0]*ys[0]/3];
  for(let j=0;j<n-1;j++){
    h[j]=xs[j+1]-xs[j];
    if(!(h[j]>0))throw Error('Unsorted flow shares');
    sec[j]=(ys[j+1]-ys[j])/h[j];
  }
  function end(a,b,x,y) {
    const trial=((2*x+y)*a-x*b)/(x+y);
    return a*trial<=0?0:(a*b<0&&Math.abs(trial)>3*Math.abs(a)?3*a:trial);
  }
  m[0]=end(sec[0],sec[1],h[0],h[1]);
  m[n-1]=end(sec[n-2],sec[n-3],h[n-2],h[n-3]);
  for(let j=1;j<n-1;j++){
    const a=sec[j-1],b=sec[j],u=2*h[j]+h[j-1],v=h[j]+2*h[j-1];
    m[j]=a*b<=0?0:(u+v)/(u/a+v/b);
  }
  for(let j=0;j<n-1;j++){
    const a=ys[j],b=m[j],c=(3*sec[j]-2*b-m[j+1])/h[j],d=(b+m[j+1]-2*sec[j])/h[j]**2;
    coeff[j]=[a,b,c,d];
    const t=h[j];
    area[j+1]=area[j]+t*(a+t*(b/2+t*(c/3+t*d/4)));
  }
  return function(x){
    // Continue pressure quadratically beyond data. No thermal extrapolation.
    if(x<xs[0]||x>xs[n-1]){
      const i=x<xs[0]?0:n-1,k=ys[i]/xs[i]**2;
      return {p:k*x*x,slope:2*k*x,integral:area[i]+k*(x**3-xs[i]**3)/3};
    }
    let i=0,r=n-1;
    while(i+1<r){const j=(i+r)>>1;if(x<xs[j])r=j;else i=j}
    const [a,b,c,d]=coeff[i],t=x-xs[i];
    return {p:a+t*(b+t*(c+t*d)),slope:b+t*(2*c+3*d*t),
      integral:area[i]+t*(a+t*(b/2+t*(c/3+t*d/4)))};
  }
}
function evaluate(g,table,mask,skinIndex,K=.6,anchor=true,sub=1,terminal=1){
  const solve=typeof network==='function'?network:require('./network.js');
  const xs=table.shares,skin=table.skins[skinIndex],rows=table.rows[skinIndex];
  if(!rows||!table.geometry)throw Error('Missing jacket table');
  const key=JSON.stringify(g);
  if(evaluate.cache?.key!==key || evaluate.cache.table!==table){
    const ref=table.rows[0],j=xs.indexOf(1);
    if(j<0||table.skins[0]!==.5)throw Error('Missing reference case');
    // Freeze both adjustments even when K changes.
    const cold=solve(g,-1,g.loss,.6).nominalLoss-g.loss;
    evaluate.cache={key,table,offsetK:g.peak-ref[j].peak,jacketScale:(g.loss-cold)/ref[j].loss,curves:{}};
  }
  const cache=evaluate.cache;
  const offsetK=anchor?cache.offsetK:0,jacketScale=anchor?cache.jacketScale:1;
  const name=skinIndex+'_'+Boolean(anchor);
  if(!cache.curves[name]){
    const pressure=rows.map(row=>row.loss*jacketScale);
    if(!pressure.every((p,i)=>p>0&&(i===0||p>pressure[i-1])))throw Error('Non-monotone jacket loss');
    cache.curves[name]={law:jacketCurve(xs,pressure)};
    for(let quantity of ['peak','low','high'])
      cache.curves[name][quantity]=jacketCurve(xs,rows.map(row=>row[quantity]));
  }
  const c=cache.curves[name];
  const result=solve(g,mask,1,K,{sub,law:c.law,terminal});
  const minShare=Math.min(...result.mouthShares),maxShare=Math.max(...result.mouthShares);
  const x=Math.max(xs[0],Math.min(xs.at(-1),minShare));
  const thermal=q=>result.disconnected?null:c[q](x).p+offsetK;
  let j=xs.findIndex(f=>f>=x);
  if(j<0)j=xs.length-1;
  const lower=Math.max(0,j-1),weight=j===lower?0:(x-xs[lower])/(xs[j]-xs[lower]);
  const sections=rows[j].sections;
  const maxBulk=sections?Math.max(...sections.map((s,k)=>s.bulk*weight+rows[lower].sections[k].bulk*(1-weight))):null;
  return {...result,geometry:table.geometry,ratio:result.mass/g.mass,minShare,maxShare,maxBulk,
    propertyExtrapolated:maxBulk!==null&&maxBulk>625,
    offsetK,jacketScale,headError:result.pressureResidual,skin,
    valid:minShare>=Math.max(.5,xs[0])-1e-10&&maxShare<=Math.min(1.05,xs.at(-1))+1e-10,
    peak:thermal('peak'),low:thermal('low'),high:thermal('high')};
}
if(typeof module!=='undefined'&&module.exports)module.exports=evaluate;
