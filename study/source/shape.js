// millimetres. Coordinates x, -z, y for Three. Edge ids 1..63 in binary heap order.
const tau=Math.PI*2
function profile(g,z){
 let i=0;while(i<g.z.length-2&&z<g.z[i+1])i++
 let f=Math.min(1,Math.max(0,(z-g.z[i])/(g.z[i+1]-g.z[i]))),mix=a=>a[i]*(1-f)+a[i+1]*f
 return {r:mix(g.r),d:mix(g.depth),n:g.count[i+(f>=.5?1:0)]}
}
function tree(g){
 let paths=[]
 for(let k=0;k<6;k++)for(let i=0;i<2**k;i++){
  let a=tau*((i+.5)/2**k-.5),b=k?tau*((Math.floor(i/2)+.5)/2**(k-1)-.5):0,
  points=[],start=k?g.fork[k-1]:-240,end=k<5?g.fork[k]:g.lip
  for(let l=0;l<=32;l++){
   let t=l/32,u=t*t*(3-2*t),z=start+(end-start)*t,theta=b+(a-b)*u,
   r=profile(g,z).r+10+((g.tree[Math.max(k-1,0)]*(1-u)+g.tree[k]*u)*.5)*(k===5?1-u:1)
   points.push([r*Math.sin(theta),-z,r*Math.cos(theta)])
  }
  paths.push({k,i,id:2**k+i,points,r:g.tree[k]*.5})
 }
 return paths
}
function field(g){
 let edges=tree(g),mix=(a,b,s)=>Math.min(a,b)-Math.max(0,s-Math.abs(a-b))**2/(4*s)
 return ([x,y,w])=>{
  let R=Math.hypot(x,w),z=-y,{r,d,n}=profile(g,z),a=Math.atan2(x,w),v=R-r-g.wall,
  groove=Math.max(Math.abs(R*Math.sin(a-tau*Math.round(a*n/tau)/n))-g.width/2,-v,v-d),
  ring=Math.hypot(R-g.r[0]-10,z-g.lip)-g.ring/2,metal=Math.max(r-R,v-d-3,z-g.lip,g.z.at(-1)-z,-groove)
  let inner=ring,outer=ring-2
  for(let e of edges){
   if(z< -e.points[0][1]-30||z> -e.points.at(-1)[1]+30)continue
   let D=Infinity
   for(let j=1;j<e.points.length;j++){
    let [X,Y,Z]=e.points[j-1],[A,B,C]=e.points[j];A-=X;B-=Y;C-=Z
    let t=Math.min(1,Math.max(0,((x-X)*A+(y-Y)*B+(w-Z)*C)/(A*A+B*B+C*C)))
    D=Math.min(D,Math.hypot(x-X-A*t,y-Y-B*t,w-Z-C*t)-e.r)
   }
   inner=mix(inner,D,2);outer=mix(outer,D-2,3)
  }
  return Math.max(Math.min(metal,outer),-inner)
 }
}
if(typeof module!=='undefined')module.exports={field,profile,tree}
