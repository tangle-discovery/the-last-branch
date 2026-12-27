// Keep the hydraulic assumptions and the heat exponent together within a pair.
// For positive roughness, greater heat enhancement lowers the peak at fixed flow.
function contrast(g,table,fit,k=.6,j=1){
 const at=(m,i)=>evaluate(g,table,m,i,k,fit,12,j);
 const whole=at(-1,0),pair=at(65537,0),near=at(3,0),one=at(1,0);
 const change=(a,b,kind,i)=>({
   kind,um:table.skins[i],before:a.peak,after:b.peak,
   delta:b.peak-a.peak,weak:b.high-a.high,strong:b.low-a.low,
   flow0:a.mass,flow1:b.mass,bulk:Math.max(a.maxBulk,b.maxBulk),
   fromMinShare:a.minShare,minShare:b.minShare,
   outside:!a.valid||!b.valid||a.propertyExtrapolated||b.propertyExtrapolated
 });
 return [change(whole,pair,'opposite',0),change(whole,near,'siblings',0),change(pair,one,'last',0),
 ...table.skins.slice(1).map((_,i)=>change(whole,at(-1,i+1),'skin',i+1))];
}
if(typeof module!=='undefined'&&module.exports)module.exports=contrast;
