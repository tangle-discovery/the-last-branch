/* Verify by reconstructing all pressures and mass balances, not the solver's
 * potential. Run with node check-network.js in the source folder. */
const {readFileSync}=require('node:fs');
const {createHash}=require('node:crypto');
const assert=require('node:assert/strict');
const network=require('./network.js'), {tree}=require('./shape.js');
const evaluate=require('./evaluate.js'),table=require('../table.json');
const raw=readFileSync(__dirname+'/geometry.json'),g=JSON.parse(raw);
const stats={geometry:createHash('sha256').update(raw).digest('hex'),cases:0,
  maxMassError:0,maxPressureErrorBar:0,maxPowerErrorRatio:0,
  maxMouthDelta:0,maxMassDeltaKgS:0,maxLossDeltaBar:0,examples:[]};
assert.equal(stats.geometry,table.geometry,'Geometry mismatch');
const L=tree(g).map(e=>e.points.slice(1).reduce((s,b,i)=>
  s+Math.hypot(b[0]-e.points[i][0],b[1]-e.points[i][1],b[2]-e.points[i][2]),0));
const rho=427.3039524949241,circum=2*Math.PI*(g.r[0]+10)/1e3;
const dynamic=(q,area)=>q*Math.abs(q)/(2*rho*area*area*1e5);
const area=d=>Math.PI*(d/2000)**2;
const sum=a=>a.reduce((x,y)=>x+y,0),maxAbs=(a,x)=>Math.max(a,Math.abs(x));
function audit(mask,jacket,k,sub,sol=network(g,mask,jacket,k,{sub})) {
  const {mass,loss,feeds,mouthShares,arcFlow}=sol;
  const n=arcFlow.length,mouths=mouthShares.length;
  assert(mass>0 && mass<=g.mass+1e-9);
  assert(Math.abs(Math.max(mass/g.mass,loss/(g.supply-g.back))-1)<1e-10);
  assert(mouths===g.count[0] && n===32*sub);
  let massErr=Math.abs(sum(feeds)-mass);
  massErr=maxAbs(massErr,mass-g.mass*sum(mouthShares)/mouths);
  const slotArea=g.slot*.001*circum/n,slotPressure=[],treeFlow=Array(64).fill(0);
  let power=0,dpErr=0;
  for(let i=0;i<n;i++){
    const anyFeed=i%sub===0 ? feeds[i/sub] : 0;
    const shares=mouthShares.slice(i*mouths/n,(i+1)*mouths/n);
    const q=sum(shares)*g.mass/mouths;
    assert(q>0);
    massErr=maxAbs(massErr,q+arcFlow[i]-arcFlow[(i+n-1)%n]-anyFeed);
    slotPressure[i]=(typeof jacket==='function'?jacket(shares[0]):jacket*shares[0]**2)+dynamic(q,slotArea);
    power+=q*slotPressure[i];
  }
  for(let i=0;i<n;i++){
    const drop=.015*circum/n/(g.ring/1000)*dynamic(arcFlow[i],area(g.ring));
    dpErr=maxAbs(dpErr,slotPressure[i]-slotPressure[(i+1)%n]-drop);
    power+=arcFlow[i]*drop;
  }
  for(let i=0;i<32;i++){
    const open=(mask>>>i)&1;
    if(!open)assert(feeds[i]===0);
    else assert(feeds[i]>0);
    treeFlow[32+i]=feeds[i];
  }
  for(let i=31;i>0;i--)treeFlow[i]=treeFlow[2*i]+treeFlow[2*i+1];
  const treeLoss=[0];
  for(let i=1;i<=63;i++){
    const d=g.tree[Math.floor(Math.log2(i))];
    const drop=(.015*L[i-1]/d+(i>1?k:0)+(i>=32?1:0))*dynamic(treeFlow[i],area(d));
    power+=treeFlow[i]*drop;
    treeLoss[i]=treeLoss[i>>1]+drop;
    if(i>=32&&treeFlow[i]>0)dpErr=maxAbs(dpErr,loss-treeLoss[i]-slotPressure[(i-32)*sub]);
  }
  stats.cases++;
  stats.maxPressureErrorBar=Math.max(stats.maxPressureErrorBar,dpErr);
  stats.maxMassError=Math.max(stats.maxMassError,massErr/mass);
  stats.maxPowerErrorRatio=maxAbs(stats.maxPowerErrorRatio,power/(loss*mass)-1);
  return sol;
}
for(let mask of [-1,-2,0x10001,3,1,0x80000000,0x55555555,0x0f0f0f0f,0xff,0x30030000]){
  for(let k of [.3,.6,1]){
    for(let jacket of [40,83,240]){
      const a=audit(mask,jacket,k,1),b=audit(mask,jacket,k,12);
      b.mouthShares.forEach((x,j)=>stats.maxMouthDelta=maxAbs(stats.maxMouthDelta,x-a.mouthShares[j]));
      stats.maxMassDeltaKgS=maxAbs(stats.maxMassDeltaKgS,b.mass-a.mass);
      stats.maxLossDeltaBar=maxAbs(stats.maxLossDeltaBar,b.loss-a.loss);
      if(k===.6&&jacket===83)stats.examples.push({
        mask:(mask>>>0).toString(16).padStart(8,'0'),massKgS:b.mass,
        nominalLossBar:b.nominalLoss,actualLossBar:b.loss,minShare:Math.min(...b.mouthShares),
        signedPeakArcKgS:b.arcFlow.reduce((a,b)=>Math.abs(a)>Math.abs(b)?a:b)});
    }
  }
}
let rng=0x5ca1ab1e;
for(let i=0;i<128;i++){
  rng=(Math.imul(1664525,rng)+1013904223)>>>0;
  audit(rng,100,.6,1);
}
const sealed=network(g,0);
assert(sealed.mass===0&&sealed.disconnected);
assert.throws(()=>network(g,-1,-1));
assert.throws(()=>network(g,-1,83,.6,{sub:5}));
stats.quadraticCases=stats.cases;
stats.maxPeakGridDeltaK=0;
// Independent cubic evaluation for the uniform tabulation grid.
// This reconstructs local pressure directly from endpoint values and
// harmonic interior slopes using the Hermite basis (not a primitive).
function independent(row,s,key='loss'){
  const x=table.shares,y=row.map(a=>a[key]),l=x.length-1,h=x[1]-x[0];
  if(s<x[0]||s>x[l]){
    const i=s<x[0]?0:l;
    return key==='loss'?y[i]*(s/x[i])**2:y[i];
  }
  const sec=i=>y[i+1]-y[i];
  const m=i=>i===0?(3*sec(0)-sec(1))/2:i===l?(3*sec(l-1)-sec(l-2))/2:
    2/(1/sec(i-1)+1/sec(i));
  const i=Math.min(l-1,Math.floor((s-x[0])/h)),t=(s-x[i])/h;
  return (1+2*t)*(1-t)**2*y[i]+t*(1-t)**2*m(i)+t*t*(3-2*t)*y[i+1]-t*t*(1-t)*m(i+1);
}
for(let skin of [0,3,7])for(let anchor of [true,false])for(let k of [.3,.6,1]){
  for(let mask of [-1,-2,1,3,65537,0x30030000]){
    const coarse=evaluate(g,table,mask,skin,k,anchor,1);
    const fine=evaluate(g,table,mask,skin,k,anchor,12);
    for(const r of [coarse,fine]){
      const pressure=s=>independent(table.rows[skin],s)*r.jacketScale;
      audit(mask,pressure,k,r.arcFlow.length/32,r);
      assert(Math.abs(r.peak-independent(table.rows[skin],r.minShare,'peak')-r.offsetK)<1e-7);
      assert(r.valid===(r.minShare>=.5&&r.maxShare<=1.05));
    }
    stats.maxPeakGridDeltaK=maxAbs(stats.maxPeakGridDeltaK,coarse.peak-fine.peak);
  }
}
stats.coupledCases=stats.cases-stats.quadraticCases;
assert(stats.maxMassError<1e-6);
assert(stats.maxPressureErrorBar<1e-7);
assert(stats.maxPowerErrorRatio<1e-8);
console.log(JSON.stringify(stats,null,2));
