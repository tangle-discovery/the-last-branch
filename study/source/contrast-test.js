const fs=require('fs'), crypto=require('crypto');
const g=require('./geometry.json'),table=require('../table.json');
global.evaluate=require('./evaluate.js');
const contrast=require('./contrasts.js');
const geometry=crypto.createHash('sha256').update(fs.readFileSync(__dirname+'/geometry.json')).digest('hex')
if(geometry!==table.geometry)throw Error('Geometry mismatch')
let lines=['geometry,baseline,K,j,kind,grain_um,from_K,to_K,delta_K,delta_0266_K,delta_0487_K,from_kg_s,to_kg_s,max_bulk_K,from_min_share,min_share,extrapolated']
for(const fit of [true,false])for(const [k,j] of [[.6,1],[.3,1],[1,1],[.6,1.85]]){
 for(const r of contrast(g,table,fit,k,j)){
  let values=Object.values(r)
  if(!values.slice(1,-1).every(Number.isFinite))throw Error('non-finite comparison')
  lines.push([geometry,fit?'parent':'direct',k,j,...values].join(','))
 }
}
if(lines.length!==81)throw Error('missing comparison')
fs.writeFileSync(__dirname+'/../contrast.csv',lines.join('\n')+'\n')
// Locate the change in the *calibration*, without varying pump or jacket boundary pressure.
// g.loss is the assumed total loss of the intact, polished reference at the capped flow.
let direct=global.evaluate(g,table,-1,0,.6,false,12)
let roots=[]
for(let [exponent,q] of [[.266,'high'],[.4092585190571006,'peak'],[.487,'low']]){
 const trials=[]
 function test(loss){
   const settings={...g,loss}
   const a=global.evaluate(settings,table,-1,0,.6,true,12)
   const b=global.evaluate(settings,table,-1,3,.6,true,12)
   if(!a.valid||!b.valid||a.propertyExtrapolated||b.propertyExtrapolated)throw Error('Thermal domain')
   const diff=b[q]-a[q]
   trials.push({reference_bar:loss,jacket_multiplier:a.jacketScale,polished_kg_s:a.mass,comparison_kg_s:b.mass,delta_K:diff})
   return diff
 }
 let lo=g.loss,hi=direct.nominalLoss,lower=test(lo),upper=test(hi)
 let bracket=null
 if(lower*upper<=0){
   for(let i=0;i<18;i++){
     let mid=(lo+hi)/2
     if(test(mid)*lower>0)lo=mid;else hi=mid
   }
   bracket=[lo,hi]
 }
 roots.push({exponent,bracket,trials})
 console.log(exponent,bracket)
}
fs.writeFileSync(__dirname+'/../sign-threshold.json',JSON.stringify({geometry,grain_um:[.5,3.125],K:.6,mouths:384,roots},null,2)+'\n')
