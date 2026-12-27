/* Offline breaking curves. This uses the same local thermal interpolation as
 * the page. Input masks are enumerated near both ends and searched elsewhere. */
const {readFileSync,writeFileSync}=require('node:fs');
const {createHash}=require('node:crypto');
const evaluate=require('./evaluate.js');
const g=require('./geometry.json'),table=require('../table.json');
const hash=createHash('sha256').update(readFileSync(__dirname+'/geometry.json')).digest('hex');
if(hash!==table.geometry)throw Error('Table geometry mismatch');
const lines=['geometry,adjustment,grain_um,open_tips,selection,mask_hex,peak_K,band_low_K,band_high_K,mass_kg_s,loss_bar,nominal_loss_bar,min_share,valid,coverage,patterns_examined,patterns_possible,refined_patterns,mass_residual,pressure_residual_bar,coarse_peak_K,peak_K_fork03,peak_K_fork10,max_bulk_K,property_extrapolated,all_band_cases_in_domain,peak_K_terminal185,loss_bar_terminal185'];
function choose(n,k){let c=1;for(let j=1;j<=k;j++)c=c*(n-j+1)/j;return Math.round(c)}
function each(n,k,mask,call){
  if(!k)return call(mask);
  for(let i=k-1;i<n;i++)each(i,k-1,mask|(1<<i),call);
}
function rotate(x,n){return ((x<<n)|(x>>>(32-n)))>>>0}
function rev(x,n){let y=0;while(n-->0){y=y<<1|(x&1);x>>>=1}return y>>>0}
// Half turns and reflection preserve both the ring and the binary tree.
function orbit(x){const y=rev(x,32);return [...new Set([x>>>0,y,rotate(x,16),rotate(y,16)])]}
function canonical(x){return Math.min(...orbit(x))}
function seeds(n,visit){
  if(n<=3||n>=29){
    each(32,Math.min(n,32-n),0,m=>visit(n>16?~m:m));
    return;
  }
  for(let j=0;j<32;j++){
    let a=0,b=0,c=0;
    for(let k=0;k<n;k++){
      a|=1<<k;b|=1<<Math.floor(k*32/n);c|=1<<rev(k,5);
    }
    visit(rotate(a,j));visit(rotate(b,j));visit(rotate(c,j));
  }
  let rng=n+751;
  for(let j=0;j<32;j++){
    const bag=Array.from({length:32},(_,i)=>i);
    let m=0;
    for(let k=0;k<n;k++){
      rng=(Math.imul(1664525,rng)+1013904223)>>>0;
      m|=1<<bag.splice(Math.floor(rng/4294967296*bag.length),1)[0];
    }
    visit(m);
  }
}
function search(n,skin,anchor){
  const tests=new Map(),full=n<=2||n>=30;
  const run=(mask,sub,K=.6)=>evaluate(g,table,mask,skin,K,anchor,sub);
  const visit=m=>{
    const id=canonical(m);
    if(!tests.has(id))tests.set(id,run(id,1).peak);
    return id;
  };
  seeds(n,visit);
  const ordered=()=>[...tests].sort(([x,a],[y,b])=>a-b||x-y).map(([id])=>id);
  if(n>3&&n<29){
    for(const index of [0,-1]){
      for(let it=0;it<4;it++){
        const base=ordered().at(index);
        for(let i=0;i<32;i++)if(base&(1<<i)){
          for(let j=0;j<32;j++)if(!(base&(1<<j)))visit(base^(1<<i)^(1<<j));
        }
        if(ordered().at(index)===base)break;
      }
    }
  }
  const coarse=ordered();
  const finalists=full?coarse:[...new Set([...coarse.slice(0,8),...coarse.slice(-8)])];
  const resolved=finalists.map(mask=>[mask,run(mask,12)]).sort(([x,a],[y,b])=>a.peak-b.peak||x-y);
  const count=masks=>masks.reduce((s,x)=>s+orbit(x).length,0);
  const total=choose(32,n),tested=count(coarse),refined=count(finalists);
  if((full&&refined!==total)||((n<=3||n>=29)&&tested!==total))throw Error('Enumeration error');
  for(const [selection,id] of [['coolest',0],['hottest',-1]]){
    const [mask,r]=resolved.at(id),low=run(mask,12,.3),high=run(mask,12,1),jet=evaluate(g,table,mask,skin,.6,anchor,12,1.85);
    if(r.residual>1e-6||r.headError>1e-7||!(r.low<=r.peak&&r.peak<=r.high))throw Error('Bad solution');
    const bandMin=Math.min(r.low,low.low,high.low,jet.low),bandMax=Math.max(r.high,low.high,high.high,jet.high);
    lines.push([hash,anchor?'anchored':'raw',r.skin,n,selection,'0x'+mask.toString(16).padStart(8,'0'),
      r.peak,bandMin,bandMax,r.mass,r.loss,r.nominalLoss,r.minShare,r.valid,
      refined===total?'exhaustive':tested===total?'exhaustive_coarse':'search',
      tested,total,refined,r.residual,r.headError,tests.get(mask),low.peak,high.peak,r.maxBulk,r.propertyExtrapolated,
      [r,low,high,jet].every(x=>x.valid&&!x.propertyExtrapolated),jet.peak,jet.loss].join(','));
  }
}
for(let anchor of [true,false])for(let skin of [0,3,7]){
  for(let n=32;n>=1;n--)search(n,skin,anchor);
  console.error('completed',anchor?'anchored':'raw',table.skins[skin],'um');
}
writeFileSync(__dirname+'/../breaking.csv',lines.join('\n')+'\n');
