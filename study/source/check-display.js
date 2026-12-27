// Replay both scales and the plotted ranges from the same masks used by the page.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const evaluate=require('./evaluate.js'),g=require('./geometry.json'),table=require('../table.json');
const geometry=crypto.createHash('sha256').update(fs.readFileSync(path.join(__dirname,'geometry.json'))).digest('hex');
if(table.geometry!==geometry)throw Error('Geometry mismatch');
const file=f=>path.join(__dirname,'..',f)
let [header,...data]=fs.readFileSync(file('breaking.csv'),'utf8').trim().split('\n')
const labels=header.split(',');
const report={geometry,tests:0,max_peak_error_K:0,max_band_error_K:0,max_mass_error_kg_s:0,anchor_changed:false};
for(const ln of data){
 const r=Object.fromEntries(ln.split(',').map((v,i)=>[labels[i],v]));
 if(r.geometry!==geometry)throw Error('Geometry mismatch');
 const mask=Number(r.mask_hex),skin=table.skins.indexOf(+r.grain_um),anchor=r.adjustment==='anchored';
 if(skin<0||mask.toString(2).split('1').length-1!==+r.open_tips)throw Error('Invalid row');
 const sims=[[.6,1],[.3,1],[1,1],[.6,1.85]].map(([k,j])=>evaluate(g,table,mask,skin,k,anchor,12,j));
 const lo=Math.min(...sims.map(x=>x.low)),hi=Math.max(...sims.map(x=>x.high)),base=sims[0];
 report.max_peak_error_K=Math.max(report.max_peak_error_K,Math.abs(r.peak_K-base.peak))
 report.max_band_error_K=Math.max(report.max_band_error_K,Math.abs(lo-r.band_low_K),Math.abs(hi-r.band_high_K))
 report.max_mass_error_kg_s=Math.max(report.max_mass_error_kg_s,Math.abs(r.mass_kg_s-base.mass))
 report.anchor_changed ||= sims.some(x=>x.offsetK!==base.offsetK||x.jacketScale!==base.jacketScale)
 report.tests++;
}
if(report.tests!==384||report.anchor_changed||!(report.max_band_error_K<1e-6&&report.max_peak_error_K<1e-6&&report.max_mass_error_kg_s<1e-9))throw Error(JSON.stringify(report))
console.log(JSON.stringify(report,null,2))
