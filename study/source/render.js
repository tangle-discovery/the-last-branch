import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
const V=T.Vector3,pi=Math.PI,scene=new T.Scene(),camera=new T.PerspectiveCamera(29,1,10,45000)
const renderer=new T.WebGLRenderer({canvas:document.querySelector('#metal'),antialias:false,alpha:true,preserveDrawingBuffer:true})
const machine=new T.Group(),micro=new T.Group()
scene.add(machine,micro)
const clockU={value:0},grainU={value:.05}
function surface(c,shine=.45,rough=0){
 return new T.ShaderMaterial({side:T.DoubleSide, uniforms:{t:clockU,base:{value:new T.Color(c)},rough:{value:rough},grain:grainU,polish:{value:shine},lit:{value:0}},
 vertexShader:`varying vec3 vN,vP,loc; varying vec2 tex;
 void main(){loc=position;tex=uv;vN=normalMatrix*normal;vP=(modelViewMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*vec4(vP,1.);}`,
 fragmentShader:`
 varying vec3 vN,vP,loc;varying vec2 tex;uniform vec3 base;uniform float polish,rough,lit,t,grain;
 float h(vec3 x){x=fract(x*.1031);x+=dot(x,x.yzx+33.33);return fract((x.x+x.y)*x.z);}
 float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+1.),f.x),f.y),f.z);}
 float band(float x,float b,float w){return exp(-pow(abs(x-b)/w,2.));}
 void main(){
 vec3 n=normalize(vN),v=normalize(-vP);if(dot(n,v)<0.)n=-n;
 float z=h(vec3(gl_FragCoord.xy,0.))-.5,a=noise(loc*.28),b=noise(loc*2.);
 float g=rough>0.?sqrt(grain/.05):.1;
 n=normalize(n+g*.21*(vec3(b,a,h(floor(loc*3.)))-.5)+.05*z);
 vec3 r=reflect(-v,n); float f=pow(1.-max(0.,dot(n,v)),3.);
 float k=polish+.16*g;float key=band(r.x,-.65,.11+k*.42)*smoothstep(-.65,.4,r.y);
 float fill=band(r.x,.57,.05+.29*k)*smoothstep(-.9,.2,r.z);
 float rim=band(r.z,-.7,.16+.22*k);
 vec3 env=vec3(.045,.055,.075)+vec3(.27,.31,.37)*max(0.,n.y*.6+.4)
 +vec3(1.6,1.8,2.2)*key+vec3(1.5,1.25,1.)*fill+vec3(.76,.99,1.3)*rim
 +vec3(.8,.36,.13)*band(r.y,-.62,.18)+vec3(.45)*band(r.y,.83,.06+.24*k)
 +vec3(.21,.25,.28)*band(r.x,-.18,.02+.09*k);
 vec3 col=env*base*(.86+.14*a+.12*b+z*.14)+f*vec3(.19,.23,.27);
 if(rough>0.){
  float depth=clamp(-loc.z/1950.,0.,1.);
  float edge=1.-smoothstep(0.,90.,abs(abs(loc.x)-650.));
  col*= (.40+.60*a+.26*z*g)*(1.-.90*sqrt(depth))*(.51+.56*max(0.,dot(n,normalize(vec3(-.56,.22,1.)))));
  col+=base*.12*edge*(1.-depth);
  col+=vec3(.005,.12,.125)*pow(depth,6.)*(.8+.2*sin(.006*loc.y-t*2.));
 }
 col+=vec3(.04,.52,.59)*lit*(.36+1.7*pow(.5+.5*cos(tex.x*26.-t*5.),9.));
 col=col/(.75+col);gl_FragColor=vec4(pow(col,vec3(.4545))+z*.023,1.);
 }`})
}
const microMaterial=surface(0xff8543,.36,1)
function grainSurface(g){
 let w=g.width*500,d=g.depth[3]*1000,p=2000*pi*g.r[3]/g.count[3]
 let cross=[[-2*p,0],[-w-28,0],[-w,-28],[-w,-d+24],[-w+24,-d],[w-24,-d],[w,-d+24],[w,-28],[w+28,0],[2*p,0]]
 let points=[]
 for(let j=1;j<cross.length;j++){
  let [x,z]=cross[j-1],[X,Z]=cross[j],n=Math.ceil(Math.hypot(X-x,Z-z)/18)
  for(let i=0;i<n;i++)points.push([x+(X-x)*i/n,z+(Z-z)*i/n,(z-Z)/Math.hypot(X-x,Z-z),(X-x)/Math.hypot(X-x,Z-z)])
 }
 let m=points.length,N=355,geom=new T.PlaneGeometry(1,1,m-1,N),attr=geom.attributes.position,seed=134
 function rand(){seed=seed*16807%2147483647;return seed/2147483647}
 let heights=Float32Array.from({length:m*(N+1)},()=>rand()**3)
 let o=new T.Mesh(geom,microMaterial);micro.add(o)
 return ks=>{
  for(let j=0;j<=N;j++)for(let i=0;i<m;i++){
   let [x,z,nx,nz]=points[i],idx=j*m+i,
   h=ks*(.6*heights[idx]+.4*heights[Math.floor(j/3)*m+Math.floor(i/3)])
   attr.setXYZ(idx,x+h*nx,7500-15000*j/N,z+h*nz)
  }
  attr.needsUpdate=true;geom.computeVertexNormals();grainU.value=ks/1000
 }
}
const soft=/swiftshader|llvmpipe/i.test(renderer.getContext().getParameter(renderer.getContext().getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL||7937));let studio;const travel={value:0},tempU={value:968},phaseU={value:0}
const twigs=[],arcs=[],tips=[],bell=new T.Group(),batches=[],scars=new T.Group(),flowArcs=[]
machine.add(bell,scars)
function environment(){
 const w=512,h=256,pixels=new Float32Array(w*h*4)
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  let u=x/w,v=y/h,j=(y*w+x)*4
  let area=(x0,y0,dx,dy)=>Math.exp(-Math.pow((u-x0)/dx,8)-Math.pow((v-y0)/dy,8))
  let warm=area(.86,.55,.058,.23)*6+area(.42,.72,.038,.13)*2,white=area(.67,.82,.21,.046)*7+area(.08,.57,.027,.25)*8+area(.96,.52,.011,.25)*3,
  blue=area(.325,.54,.065,.26)*5+area(.56,.47,.014,.34)*4,fill=.085+v**4*.31
  pixels.set([warm+white+blue*.57+fill,warm*.79+white+blue*.78+fill,warm*.59+white+blue+fill,1],j)
 }
 let data=new T.DataTexture(pixels,w,h,T.RGBAFormat,T.FloatType);data.mapping=T.EquirectangularReflectionMapping;data.needsUpdate=true
 studio=data;
 if(soft){
 data.mapping=T.UVMapping;data.generateMipmaps=true;data.minFilter=T.LinearMipMapLinearFilter;data.magFilter=T.LinearFilter;data.wrapS=T.RepeatWrapping;
 }else scene.environment=data;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05
}
function alloy(){
 if(soft)return new T.ShaderMaterial({uniforms:{travel,tempU,phaseU,clockU,env:{value:studio}},vertexColors:true,side:T.DoubleSide,vertexShader:`
 attribute vec4 path;attribute float flag;varying vec3 n,v,c;varying float hot,fault,tint;uniform float travel;
 void main(){n=normalMatrix*normal;c=color;
 float shift=smoothstep(path.w*.60,path.w*.60+.40,travel);
 hot=exp(-abs(position.y)/22.)*step(.1,flag);fault=step(.0001,shift)*step(flag,-.5);tint=step(1.9,flag);
 v=-(modelViewMatrix*vec4(position+path.xyz*shift,1.)).xyz;gl_Position=projectionMatrix*vec4(-v,1.);}`,
 fragmentShader:`varying vec3 n,v,c;varying float hot,fault,tint;uniform float phaseU,tempU,clockU;uniform sampler2D env;
 void main(){vec3 N=normalize(n),V=normalize(v);if(dot(N,V)<0.)N=-N;
 vec3 r=reflect(-V,N);
 vec2 uv=vec2(atan(r.z,r.x)/6.283185+.5,asin(r.y)/3.141593+.5);
 vec3 L=textureLod(env,uv,4.05).rgb;
 float fres=pow(max(0.,1.-dot(N,V)),5.);
 float a=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))));
 vec3 outC=(.125+L*.49+.104*N.y)*mix(c,vec3(.66),fres*.53)*(.77+.34*a);
 outC+=vec3(.62,.006,.003)*fault;
 outC+=phaseU*hot*vec3(.98,.17,.018)*clamp((tempU-855.)/190.,.08,1.6);
 outC+=phaseU*tint*vec3(.028,.26,.28)*(.52+.32*sin(v.y*.06+clockU*3.));
 gl_FragColor=vec4(pow(outC/(.83+outC),vec3(.4545)),1.);
 }`})

 let m=new T.MeshStandardMaterial({vertexColors:true,roughness:.36,metalness:.94,side:T.DoubleSide})
 m.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,{travel,tempU,phaseU,clockU})
  shader.vertexShader='attribute vec4 path;attribute float flag;varying float fault,hot,tint;uniform float travel;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
   float shift=smoothstep(path.w*.60,path.w*.60+.40,travel);
   fault=step(.0001,shift)*step(flag,-.5);
   hot=exp(-abs(position.y)/22.0)*step(.1,flag);
   tint=step(1.9,flag);
   vec3 transformed=position+path.xyz*shift;`)
  shader.fragmentShader='varying float fault,hot,tint;uniform float tempU,phaseU,clockU;\n'+shader.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    float rnd=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))));
    roughnessFactor+=.085*(rnd-.5);`).replace('#include <opaque_fragment>',`
    outgoingLight*=.87+.18*rnd;
    outgoingLight+=vec3(.62,.006,.003)*fault;
    outgoingLight+=phaseU*hot*vec3(.98,.17,.018)*clamp((tempU-855.)/190.,.08,1.6);
    outgoingLight+=phaseU*tint*vec3(.028,.26,.28)*(.45+.32*sin(vViewPosition.y*.06+clockU*3.));
    #include <opaque_fragment>`)
 }
 return m
}
async function unzip(value,raw=true){
 const u=Uint8Array.from(atob(value),x=>x.charCodeAt(0))
 return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream(raw?'deflate-raw':'deflate'))).arrayBuffer())
}
async function build(g){
 environment()
 const p=assembly,d={},unzig=n=>(n>>>1)^-(n&1)
 await Promise.all(Object.keys(p.bin).map(async k=>d[k]=await unzip(p.bin[k])))
 const cuts=await unzip(p.branch,false),ambient=await unzip(p.occlusion,false)
 function ints(key){
  let src=d[key],n=src.length/4
  return Int32Array.from({length:n},(_,j)=>unzig(src[j]|src[j+n]<<8|src[j+n*2]<<16|src[j+n*3]<<24))
 }
 let spec=ints('mesh'),use=ints('use'),part=ints('part'),inst=ints('inst'),cur=0,vi=0,meshes=[]
 for(let i=0;i<p.meshes;i++){
  let n=spec[i*3],size=spec[i*3+1]*3,pts=new Float32Array(3*n),f=new Uint32Array(size),v=0
  for(let j=0;j<size;j++){
   let value=0,shift=0,b
   do {b=d.idx[cur++];value|=(b&127)<<shift;shift+=7}while(b&128)
   f[j]=v-value;if(!value)v++
  }
  for(let j=0;j<3*n;j++,vi++)pts[j]=(j>=3?pts[j-3]:0)+unzig(d.lo[vi]|d.hi[vi]<<8)*p.step
  meshes.push({pts,f})
 }
 let N=0,F=0
 for(let j of use){N+=meshes[j].pts.length/3;F+=meshes[j].f.length}
 let xyz=new Float32Array(N*3),colors=new Uint8Array(N*3),path=new Float32Array(N*4),flag=new Int8Array(N),I=new Uint32Array(F),
 A=Array(12).fill(0),v=0,t=0,ti=0,branchIds=Array.from({length:64},()=>[]),core=[],upper=[]
 for(let j=0;j<p.n;j++){
  let k=part[j],m=use[j],{pts,f}=meshes[m],mat=d.matOf[m],type=p.mats[mat],ord=1-p.orders[k],
  casting=k===2216||k===2217,cu=mat===0,shiny=mat===2||mat===3||mat===4
  for(let h=0;h<12;h++)A[h]+=inst[h*p.n+j]*(h>=9?.05:1/16384)
  let flip=A[0]*(A[4]*A[8]-A[5]*A[7])-A[3]*(A[1]*A[8]-A[2]*A[7])+A[6]*(A[1]*A[5]-A[2]*A[4])<0
  let c=cu?[234,95,34]:shiny?[199,203,204]:mat===52?[143,141,134]:type.slice(1,4).map(a=>Math.min(255,a*299))
  for(let l=0;l<pts.length;l+=3){
   let x=pts[l],y=pts[l+1],z=pts[l+2],b=v+l/3
   xyz[3*b]=A[0]*x+A[3]*y+A[6]*z+A[9]
   xyz[3*b+1]=A[2]*x+A[5]*y+A[8]*z+A[11]
   xyz[3*b+2]=-A[1]*x-A[4]*y-A[7]*z-A[10]
   let shade=.19+.81*ambient[b]/255
   for(let t=0;t<3;t++)colors[3*b+t]=Math.round(c[t]*shade);flag[b]=casting?1:k>=2218?-1:k<4?1:0
   path.set([p.travel[k*3],p.travel[k*3+2],-p.travel[k*3+1],ord],4*b)
  }
  for(let l=0;l<f.length;l+=3){
   let id=cuts[ti++],a=v+f[l],b=v+f[l+(flip?2:1)],c=v+f[l+(flip?1:2)]
   I[t++]=a;I[t++]=b;I[t++]=c
   if(id){branchIds[id].push(a,b,c);flag[a]=flag[b]=flag[c]=2}
   else (k<39||casting?core:upper).push(a,b,c)
  }
  v+=pts.length/3
 }
 const geom=new T.BufferGeometry()
 geom.setAttribute('position',new T.BufferAttribute(xyz,3));geom.setAttribute('color',new T.BufferAttribute(colors,3,true))
 geom.setAttribute('path',new T.BufferAttribute(path,4));geom.setAttribute('flag',new T.BufferAttribute(flag,1))
 geom.setIndex(new T.BufferAttribute(I,1));geom.computeVertexNormals()
 const m=alloy(),attr=geom.attributes
 function object(idx){
  let geo=new T.BufferGeometry()
  if(idx.length<200000){
   let local=[...new Set(idx)],ids=new Map(local.map((id,i)=>[id,i]))
   for(let [k,a] of Object.entries(attr)){
    let arr=new a.array.constructor(local.length*a.itemSize)
    for(let i=0;i<local.length;i++)for(let j=0;j<a.itemSize;j++)arr[i*a.itemSize+j]=a.array[local[i]*a.itemSize+j]
    geo.setAttribute(k,new T.BufferAttribute(arr,a.itemSize,a.normalized))
   }
   idx=idx.map(i=>ids.get(i))
  }else for(let a of Object.keys(attr))geo.setAttribute(a,attr[a])
  geo.setIndex(new T.BufferAttribute(Uint32Array.from(idx),1))
  let o=new T.Mesh(geo,m);o.frustumCulled=false;machine.add(o);return o
 }
 object(core);const top=object(upper);batches.push(top)
 for(let j=2;j<64;j++)twigs.push({id:j,pipe:object(branchIds[j]),k:Math.floor(Math.log2(j)),i:j-2**Math.floor(Math.log2(j))})
 const lining=soft?surface(0x777678,.59):new T.MeshStandardMaterial({color:0xa9a7a2,roughness:.43,metalness:.97,side:T.DoubleSide})
 const frost=new T.MeshStandardMaterial({color:0xb5d5e2,emissive:0x869c9f,roughness:.68,metalness:.21,side:T.DoubleSide})
 const scarMetal=new T.MeshStandardMaterial({color:0xc4bdb2,roughness:.33,metalness:.87,emissive:soft?0x574737:0,side:T.DoubleSide})
 const lumen=new T.MeshBasicMaterial({color:0x110e0b,side:T.DoubleSide})
 // Only back the opened end pitches. Leave intact metal and its normals untouched.
 const profileAt=(z)=>p.profile.reduce((a,b)=>Math.abs(a[0]-z)<Math.abs(b[0]-z)?a:b)[1]
 function exposedSkin(j){
  // Project the removed triangles onto the measured shell. Retain its shading
  // at the cut boundary, without drawing a rectangular plate over adjacent metal.
  let geo=twigs[30+j].pipe.geometry.clone()
  let {position:pos,normal:nor,flag,color}=geo.attributes
  for(let t=0;t<pos.count;t++){
   let x=pos.getX(t),z=pos.getZ(t),y=-pos.getY(t),r=Math.hypot(x,z)
   let h=Math.floor(y/2)*2,u=(y-h)/2
   let R=Math.min(r,profileAt(h)*(1-u)+profileAt(h+2)*u+3.95)
   pos.setXYZ(t,R*x/r,-y,R*z/r)
   nor.setXYZ(t,x/r,.12,z/r)
   color.setXYZ(t,.49,.48,.45);flag.setX(t,1)
  }
  return new T.Mesh(geo,m)
 }
 let upperBacking=new T.LatheGeometry(p.profile.filter(([z])=>z<=370).map(([z,r])=>new T.Vector2(r+2.8,-z)).reverse(),192)
 bell.add(new T.Mesh(upperBacking,lining))
 for(let j=0;j<32;j++){
  const joint=new T.Group(),under=exposedSkin(j)
  joint.add(under)
  for(let lower of [false,true]){
   let h=lower?438:368,r=profileAt(h)+11,a=lower?(j+.5)*tau/32:(Math.floor(j/2)+.5)*tau/16+(j%2-.5)*.065
   let o=new T.Group()
   o.position.set(r*Math.sin(a),-h,r*Math.cos(a))
   o.rotation.x=lower?0:pi
   let shape=new T.LatheGeometry([[5.8,-3],[8.65,-3],[8.48,1.4],[8.85,2],[7.4,3.2],[5.9,2.9],[5.8,-3]].map(v=>new T.Vector2(...v)),24)
   let v=shape.attributes.position
   for(let q=0;q<v.count;q++)if(v.getY(q)>1)v.setY(q,v.getY(q)+.79*Math.sin(v.getX(q)*3.3+v.getZ(q)*4.5+j))
   shape.computeVertexNormals();o.add(new T.Mesh(shape,scarMetal))
   let face=new T.Mesh(new T.CircleGeometry(5.9,24),lumen);face.rotation.x=-pi/2;face.position.y=.42;o.add(face)
   let ice=new T.Mesh(new T.TorusGeometry(8,.78,4,23,4.6),frost);ice.rotation.set(pi/2,j,.3);ice.position.y=2.6;o.add(ice)
   joint.add(o)
  }
  scars.add(joint);tips.push(joint)
 }
 for(let j=0;j<32;j++){
  let a=(j+.5)*tau/32
  let curve=new T.CatmullRomCurve3(Array.from({length:9},(_,i)=>new V(228*Math.sin(a+i*tau/256),-456,228*Math.cos(a+i*tau/256))))
  let o=new T.Mesh(new T.TubeGeometry(curve,8,1.75,6,false),new T.MeshBasicMaterial({color:0x5cdde8}));machine.add(o);arcs.push(o)
  let dot=new T.Mesh(new T.SphereGeometry(3.2,7,6),new T.MeshBasicMaterial({color:0xd7ffff}))
  machine.add(dot);flowArcs.push({curve,dot})
 }
}
function split(f){travel.value=f}
