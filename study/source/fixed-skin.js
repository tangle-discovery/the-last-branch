// Evaluate all plotted skins on the complete tree at the stated pump pressure.
const {readFileSync,writeFileSync}=require('node:fs');
const {createHash}=require('node:crypto');
const evaluate=require('./evaluate.js'),g=require('./geometry.json'),table=require('../table.json');
const hash=createHash('sha256').update(readFileSync(__dirname+'/geometry.json')).digest('hex');
if(hash!==table.geometry)throw Error('Table geometry mismatch');
const lines=['geometry,adjustment,grain_um,peak_K,band_low_K,band_high_K,mass_kg_s,flow_reduction_pct,loss_bar,nominal_loss_bar,min_share,valid,max_bulk_K,property_extrapolated,all_band_cases_in_domain,pressure_residual_bar,mass_residual,offset_K,jacket_scale'];
for(const anchor of [true,false]){
  for(let id=0;id<table.skins.length;id++){
    const results=[.6,.3,1,1.85].map(k=>evaluate(g,table,-1,id,k>1?.6:k,anchor,12,k>1?k:1)),r=results[0];
    const low=Math.min(...results.map(x=>x.low)),high=Math.max(...results.map(x=>x.high));
    const reduction=100*Math.max(0,1-r.ratio);
    if(!(r.residual<1e-6&&r.headError<1e-7&&low<=r.peak&&r.peak<=high))throw Error('Out of tolerance');
    lines.push([hash,anchor?'anchored':'raw',r.skin,r.peak,low,high,r.mass,reduction<1e-9?0:reduction,r.loss,r.nominalLoss,
      r.minShare,r.valid,r.maxBulk,r.propertyExtrapolated,results.every(x=>x.valid&&!x.propertyExtrapolated),
      r.headError,r.residual,r.offsetK,r.jacketScale].join(','));
  }
}
writeFileSync(__dirname+'/../fixed-skin.csv',lines.join('\n')+'\n');
