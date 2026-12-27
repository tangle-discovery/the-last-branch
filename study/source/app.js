const $=id=>document.getElementById(id),cv=$('touch'),ctx=cv.getContext('2d'),ui=(id,s)=>$(id).innerHTML=s
let testedProbe=null;let mode='intro',mask=-1,skin=0,angle=-.37,explode=0,down=null,W,H,mob,focus=0,result,guess=16,touched=new Set(),started=performance.now(),dive=0,zoom=0,highlight=-1,cutTime=-1,art=location.hash.slice(1),timer
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),rnd=Math.round,ice='#88f4ec',cream='#fff1db',cpr='#ffa366'
const loading=build(g);let ready=false;const broken=new Set();let seenPair=false,seenAdj=false;let swiped=false,lastHeld=0,fly=[],turnTo=null
const repaint=grainSurface(g)
function resize(){
 draw.last=0;
 W=innerWidth;H=innerHeight;mob=W<=780&&H>W||H>=W
 const d=Math.min(1.8,devicePixelRatio)
 cv.width=W*d;cv.height=H*d;ctx.setTransform(d,0,0,d,0,0)
 renderer.setPixelRatio(d);renderer.setSize(W,H,false);camera.aspect=W/H;camera.updateProjectionMatrix()
}
addEventListener('resize',resize);resize()
const circle=()=>mob?[W*.5,H*.588,Math.min(.417*W,.231*H)]:[W*.787,H*.49,Math.min(.178*W,.307*H)]
const count=()=>mask.toString(2)&&Array.from({length:32},(_,j)=>mask>>>j&1).reduce((a,b)=>a+b)
function message(s){ui('toast',s);clearTimeout(timer);timer=setTimeout(()=>ui('toast',''),2400)}
function button(id,name,primary=false){return '<button id="'+id+'" class="'+(primary?'primary':'')+'">'+name+'</button>'}
function go(m){
 draw.last=0;broken.clear();mode=m;for(let o of fly)machine.remove(o);fly=[];turnTo=null;if(m==='tree')lastHeld=0;document.body.dataset.mode=m;mask=-1;skin=m==='skin'?7:0;explode=0;focus=0;down=null;highlight=-1;started=performance.now()
 if(m==='tree')angle=-.17;if(m==='skin'){repaint(50);touched.clear();touched.add(7);dive=started}
 else dive=0
 refresh()
}
function refresh(){
 let n=count(),intro=mode==='intro',play=mode==='tree',inside=mode==='skin'
 result=evaluate(g,table,mask,skin,.6,true,12)
 for(let K of [.3,1,1.85]){
  let r=evaluate(g,table,mask,skin,K>1?.6:K,true,12,K>1?K:1)
  result.bandOutside ||= !r.valid||r.propertyExtrapolated;result.low=Math.min(result.low,r.low);result.high=Math.max(result.high,r.high)
 }
 const direct=evaluate(g,table,mask,skin,.6,false,12)
 const hot=result.peak>g.limit,grey=!result.valid||result.propertyExtrapolated||result.bandOutside
 if(play&&!hot)lastHeld=32-n
 for(let e of twigs){
  let span=32>>e.k,on=Array.from({length:span},(_,j)=>mask>>>(e.i*span+j)&1).some(Boolean)
  e.pipe.visible=e.k===5?on:!broken.has(e.id)
 }
 tempU.value=result.peak;phaseU.value=play?1:0
 bell.visible=play&&broken.size>0;scars.visible=play;batches[0].visible=intro
 for(let j=0;j<32;j++){tips[j].visible=!(mask>>>j&1);arcs[j].visible=play;flowArcs[j].dot.visible=play;arcs[j].scale.y=Math.max(.3,result.ratio);arcs[j].position.y=-456*(1-arcs[j].scale.y)}
 if(mask===65537)seenPair=true;if(mask===3)seenAdj=true
 ui('eyebrow',intro?'01   /   Methane cooling':play?'01   /   Network   ·   0.5 µm':'02   /   Groove   ·   32 tips restored')
 ui('title',intro?'The last<br>branch':play?(hot?'Over the limit':n+' tips left'):(+result.skin.toFixed(3))+' µm')
 ui('copy',intro?'How many of the 32 branches can this engine lose?':play?(hot?'One branch left. Demand exceeds what it can carry.':'Break off branches until the engine overheats.'):touched.size<=1?'This is what it cares about. Run your finger along it.':skin===0?'A mirror costs heat transfer. Stroke across the groove.':skin===3||skin===4?'About as cool as it gets. Try a mirror, then roughen it again.':'Stroke along to smooth it. Across to roughen it.')
 ui('temp',intro?'':'<strong class="'+(grey?'grey':hot?'hot':'')+'">'+rnd(result.peak).toLocaleString('en-US')+' K</strong><small>'+rnd(result.low)+'–'+rnd(result.high)+' K<br>game band</small>')
 ui('flow',intro?'':result.mass.toFixed(2)+' kg/s   ·   '+rnd(100*(1-result.ratio))+'% less flow   ·   '+result.loss.toFixed(1)+' bar lost')
 ui('warn',intro?'':(testedProbe!==null?'S1 miss 117 K · ':'')+(grey?'Grey estimate · '+(!result.valid?'outside flow range':result.propertyExtrapolated?'methane above 625 K':'band reaches outside model')+'<br>':'')+'Game assumes '+g.peak+' K intact ('+result.offsetK.toFixed(0)+' K) · limit 1,000 K<br>Direct model, no pressure fit · '+rnd(direct.peak).toLocaleString('en-US')+' K at '+direct.mass.toFixed(2)+' kg/s'+(!direct.valid||direct.propertyExtrapolated?' · outside range':''))
 ui('foot',intro?'Drag right to separate':play?'Nearly polished   /   0.5 µm':'20 sections   /   flow ↑')
 ui('keys',intro?'← → separate   ·   Enter to break':play?'← → choose   ·   Space cut   ·   R reset':'↑ smooth   ·   → roughen   ·   Enter section')
 ui('actions',intro?'<label for="guess">My guess</label><input id="guess" type="number" min="0" max="31" value="'+guess+'">'+button('start','Break branches →',true):play?(hot?button('dive','Follow one groove →',true):button('pair','Leave two opposite')+button('adj','Two together')):button('inspect','Open section')+button('again','Grow it back'))
 ui('nav',intro?'':play?button('again','Reset')+(button('next','Groove →')):button('home','Whole engine'))
 if(play&&n===2){$('actions').insertAdjacentHTML('beforeend',button('turn','See other tip'));$('turn').onclick=()=>{let on=twigs.filter(e=>e.k===5&&(mask>>>e.i&1));let q=on.sort((a,b)=>Math.cos(angle+(a.i+.5)*tau/32)-Math.cos(angle+(b.i+.5)*tau/32))[0]
 let da=-(q.i+.5)*tau/32-angle;turnTo=angle+Math.atan2(Math.sin(da),Math.cos(da))}}
 ui('note',intro?'':play?(hot?'<b>You guessed '+guess+'.</b> The last cut below the limit had '+lastHeld+' branches gone.':n===32?'<b>Tap CUT or a fork.</b> You guessed '+guess+'. The game assumes the original cooling estimate. Our direct model starts too hot.':n===2?(result.high>1000?'<b>Range crosses 1,000 K.</b> '+(mask===65537?'The ring feeds all 384 mouths. Cut a tip.':'Try opposite tips.'):'<b>Below the limit across the band.</b> Cut either tip.'):'<b>'+ (32-n)+' removed.</b> The shared ring keeps all 384 mouths connected.'):((skin===3||skin===4)&&touched.has(0)?'<b>You found the cool patch.</b> Heat transfer improves before drag takes too much flow.':(touched.size===1?'<b>All 32 back. Rough skin now.</b><br>Stroke up to smooth it.':'<b>↑ Half the grain &nbsp; ↔ Double it</b> <br>Find the lowest temperature.')))
 if(inside&&touched.size>1){
  $('note').insertAdjacentHTML('beforeend','<br>'+button('compareNow','Which mattered more? →'))
  $('compareNow').onclick=showContrasts
 }
 if(intro){$('start').onclick=start;$('guess').oninput=e=>guess=clamp(rnd(+e.target.value),0,31)}
 for(let [id,fn] of Object.entries({dive:()=>go('skin'),next:()=>go('skin'),again:()=>go('tree'),home:()=>go('intro'),pair:()=>{broken.clear();mask=65537;angle=-.12;focus=0;refresh();cv.focus()},adj:()=>{broken.clear();mask=3;angle=-.16;focus=0;refresh();cv.focus()},inspect:()=>sectionAt(.5)}))if($(id))$(id).onclick=fn
}
function start(){go('tree')}
function cut(i,k=5){
 let span=32>>k,b=mask
 for(let j=0;j<span;j++)if(count()>1)mask&=~(1<<(i*span+j))
 if(mask!==b){
 for(let o of fly)machine.remove(o);fly=[]
 let obj=twigs.find(x=>x.i===i&&x.k===k).pipe.clone()
 machine.add(obj);fly.push(obj)
 
 if(k<5&&!(mask&(((1<<span)-1)<<(i*span))))for(let q=2**k+i;q<32;q*=2){for(let j=0;j<q/(2**k+i);j++)broken.add(q+j)}
 highlight=i*span;cutTime=performance.now();refresh()
 if(count()===1){let j=twigs.find(e=>e.k===5&&e.pipe.visible).i;let da=-(j+.5)*tau/32-angle;turnTo=angle+Math.atan2(Math.sin(da),Math.cos(da))}}
 else if(count()===1)message('One branch left. Follow the copper into the groove.')
}
function stroke(ds){
 if(ds===0)return
 if(skin===7&&ds>0){message('Already the roughest. Stroke up to smooth it.');return}
 if(skin===0&&ds<0){message('Already a mirror. Stroke across to add texture.');return}
 skin=clamp(skin+ds,0,7);repaint(table.skins[skin]);touched.add(skin);refresh()
}
function line(x,y,X,Y,c,w=1){ctx.beginPath();ctx.strokeStyle=c;ctx.lineWidth=w;ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.stroke()}
function label(s,x,y,c=cream,font='12px monospace',align='center'){ctx.font=font;ctx.fillStyle=c;ctx.textAlign=align;ctx.fillText(s,x,y)}
function dot(x,y,r,c){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fill()}
function point(p){
 let v=p.clone().applyMatrix4(machine.matrixWorld).project(camera)
 return [(v.x+1)*W/2,(1-v.y)*H/2,v.z]
}
function scaleRule(){
 let x=mob?W*.08:W*.407,l=H*(mob?.49:.78)*.5/1.8,y=H*(mob?.805:.843)-l
 let grad=ctx.createLinearGradient(x,0,x+17,0);grad.addColorStop(0,'#a1b2bb');grad.addColorStop(.55,'#e4e4dc');grad.addColorStop(1,'#778389')
 ctx.fillStyle=grad;ctx.fillRect(x,y,17,l)
 for(let i=0;i<=100;i++){line(x,y+i*l/100,x+(i%10?i%2?4:7:13),y+i*l/100,'#202d35',.75);if(i%20===0)label(i*5,x+22,y+i*l/100+4,'#bdc9ce','10px monospace','left')}
 label('mm',x+8,y-11)
}
function pressure(t){
 let x0=W*(mob?.355:.48),y0=H*(mob?.715:.79)
 const q=Array.from(touched).sort((a,b)=>a-b),step=mob?16:21
 function mark(i){let val=table.skins[i];return [x0+i*step,y0-(skinPlot[i].peak-880)*.30]}
 for(let i=1;i<q.length;i++)line(...mark(q[i-1]),...mark(q[i]),'#f2c9a9',1.8)
 for(let j of q){let [x,y]=mark(j);dot(x,y,skin===j?4:2.4,skin===j?ice:cream)}
 if(q.length>1){let best=q.reduce((i,j)=>skinPlot[i].peak<skinPlot[j].peak?i:j);let [x,y]=mark(best);label('Best '+rnd(skinPlot[best].peak)+' K',x,y+20,ice)}

 let x=W*(mob?.86:.88),y=H*(mob?.42:.24),h=H*(mob?.26:.36),p=result.loss/125
 line(x,y,x,y+h,'#0009',13);line(x,y+h,x,y+h*(1-p),ice,6)
 for(let i=0;i<6;i++)line(x-10,y+i*h/5,x+9,y+i*h/5,cream,.9)
 label('Δp',x,y-13);label(result.loss.toFixed(1)+' bar',x,y+h+23)
 let u=x0+step*3.5,Y=y0+39
 for(let j=0;j<8;j++){let X=u+(j-3.5)*step;dot(X,Y,skin===j?5:3,skin===j?ice:'#ffdab4ad')}
 for(let j=0;j<4;j++){
  let z=H*(.32+.38*((j/4-t*.22+100)%1)),X=W*(mob?.49:.57)
  line(X-5,z+5,X,z,'#a4fffa8a',1.5);line(X+5,z+5,X,z,'#a4fffa8a',1.5)
 }
}
function person(x,b,h){
 ctx.save();ctx.translate(x,b-h);ctx.scale(-h/1800,h/1800)
 const path=new Path2D('M -42 217 Q -71 172 -82 144 C -104 86 -78 8 -16 2 Q 71 -10 76 79 L 90 119 L 74 126 L 66 186 L 39 196 L 45 222 Q 173 241 181 294 L 200 482 L 210 548 L 215 736 L 219 787 L 191 837 L 169 807 L 166 727 L 142 571 L 129 430 L 105 590 L 124 750 L 130 876 L 111 1105 L 101 1268 Q 118 1342 102 1440 L 81 1715 L 110 1750 L 146 1763 L 149 1796 L 33 1797 L 20 1741 L 25 1504 L 13 1250 L 1 1088 L -10 955 L -40 1204 L -46 1282 Q -33 1380 -68 1526 L -97 1734 L -47 1768 L -46 1799 L -167 1800 L -167 1764 L -148 1718 L -130 1305 L -128 1191 L -150 911 L -138 732 L -117 586 L -144 442 L -153 564 L -191 756 L -190 815 L -221 845 L -240 779 L -224 705 L -213 531 L -203 339 Q -207 245 -55 226 Z')
 let grad=ctx.createLinearGradient(-210,0,210,0);grad.addColorStop(0,'#657583');grad.addColorStop(.16,'#303c47');grad.addColorStop(.87,'#27313a');grad.addColorStop(1,'#667280')
 ctx.fillStyle=grad;ctx.fill(path);ctx.strokeStyle='#8999a099';ctx.lineWidth=3;ctx.stroke(path);ctx.restore()
 label('1.80 m',x,b+17,'#9eabb4','11px monospace')
}
const ray=new T.Raycaster(),skinPlot=table.skins.map((_,i)=>evaluate(g,table,-1,i,.6,true,12))
function leadingTip(){
 return ((Math.round(-angle*32/tau-.5)%32)+32)%32
}
function cue(j){
 const a=(j+.5)*tau/32,[x,y]=point(new V(207*Math.sin(a),-410,207*Math.cos(a)))
 if(count()!==2||!mob)return [x,y,x,y]
 const k=twigs.slice(-32).find(q=>q.pipe.visible&&q.i!==j)?.i
 if(k===undefined)return [x,y,x,y]
 const b=(k+.5)*tau/32,[X,Y]=point(new V(207*Math.sin(b),-410,207*Math.cos(b)))
 if(Math.cos(angle+b)<.03||Math.hypot(X-x,Y-y)>56)return [x,y,x,y]
 return [x+(x<X?-1:1)*(32-Math.abs(x-X)*.5),y-13,x,y]
}
function cast(x,y){
 if(count()===2){
  let winner=null,best=34
  for(let q of twigs.slice(-32))if(q.pipe.visible&&Math.cos(angle+(q.i+.5)*tau/32)>.03){
   let [u,v]=cue(q.i),d=Math.hypot(x-u,y-v)
   if(d<best){best=d;winner=q}
  }
  if(winner)return winner
 }
 if(count()===32){
  let j=leadingTip(),a=(j+.5)*tau/32,[X,Y]=point(new V(207*Math.sin(a),-410,207*Math.cos(a)))
  if(Math.hypot(x-X,y-Y)<53)return twigs[j+30]
 }
 ray.setFromCamera(new T.Vector2(2*x/W-1,1-2*y/H),camera)
 let h=ray.intersectObjects(twigs.filter(e=>e.pipe.visible).map(e=>e.pipe),false)
 let e=h[0]&&twigs.find(t=>t.pipe===h[0].object)
 if(e&&h[0].point.z> -15)return e
 {
  let best=count()<=3?78:28,near=null
  twigs.slice(-32).forEach(t=>{if(!t.pipe.visible)return
   let a=(t.i+.5)*tau/32;if(Math.cos(angle+a)<.03)return;let [X,Y]=point(new V(207*Math.sin(a),-407,207*Math.cos(a))),d=Math.hypot(x-X,y-Y)
   if(d<best){best=d;near=t}
  })
  return near
 }
}
function guide(t){
 let [x0,y0]=point(new V(0,-12,78));if(!mob&&x0>W*.48){
 let x=W*.805,y=H*.19;line(x0+67,y0,x-8,y,'#dc9f74',1);label('HOT COPPER',x,y+3,cpr,'11px monospace','left')}

 let n=count()
 if(n<=2||n===32)for(let j=0;j<32;j++)if((mask>>>j&1)&&(n!==32||j===leadingTip())){
  let a=(j+.5)*tau/32,near=Math.cos(angle+a)>.03
  let [x,y,X,Y]=cue(j)
  if(near){
   if(x!==X){dot(X,Y,3,ice);line(X,Y,x,y,ice,1)}
   ctx.strokeStyle=ice;ctx.lineWidth=1.4;ctx.beginPath();ctx.arc(x,y,19+2*Math.sin(4*t),0,tau);ctx.stroke()
   if(n>1){ctx.shadowColor='#020507';ctx.shadowBlur=6;label('CUT',x,y-29,ice,'bold 13px monospace');ctx.shadowBlur=0}
  }
 }
 if(n>2&&n<32&&document.activeElement===cv&&(mask>>>focus&1)){let a=(focus+.5)*tau/32,[x,y]=point(new V(209*Math.sin(a),-413,209*Math.cos(a)));dot(x,y,5,ice)}
 let dt=t-cutTime/1000
 if(dt<.65&&highlight>=0){
  let a=(highlight+.5)*tau/32,[x,y]=point(new V(209*Math.sin(a),-413,209*Math.cos(a)))
  ctx.save();ctx.globalAlpha=clamp(1-dt/.65,0,1)
  for(let i=0;i<18;i++)dot(x+Math.sin(i*8)*dt*69,y+dt*84*Math.cos(3*i)+120*dt*dt,1+i%3,'#d3f9fa');ctx.restore()
 }
}
function draw(ms){
 if(soft&&mode==='intro'&&!down&&draw.last&&ms-started>500){requestAnimationFrame(draw);return}
 draw.last=ms;let time=ms*.001;clockU.value=time;
 if(turnTo!==null){let da=turnTo-angle;angle+=da*(soft?.55:.17);if(Math.abs(da)<.007){angle=turnTo;turnTo=null}}
 for(let o of fly){let dt=(ms-cutTime)/1000;o.visible=dt<.56;o.position.set(52*dt,-430*dt*dt,240*dt);o.rotation.y=dt*.36}
 ctx.clearRect(0,0,W,H)
 let intro=mode==='intro',play=mode==='tree',d=mode==='skin'?clamp((ms-dive)/1100,0,1):0
 d=d*d*(3-2*d)
 let aspect=W/H,hero=art==='one'||art==='poster',scale=H*(mob?.49:.78)/(1800*(1+explode*.24))
 if(play||mode==='skin')scale=Math.min(H*(mob?.435:.73)/515,W*(mob?.87:.52)/490)
 if(hero)scale=H*.80/1020
 machine.rotation.set((play||d>0)?-.33:-.32,angle+.035*Math.sin(time*.46),0)
 machine.visible=d<.75&&art!=='surface';micro.visible=d>.74||art==='surface'
 let pos=mob?(intro?.432:.50):intro?.595:.645,py=mob?(intro?.672:.585):intro?.639:.483
 if(hero){pos=.5;py=.5}
 camera.position.set(0,0,1);camera.lookAt(0,0,0);camera.position.z=H/scale/(2*Math.tan(camera.fov*pi/360))
 let zoom=1+Math.pow(d,4)*10
 if(intro){scale=scale*(1-explode)+Math.min((mob?.885:.63)*W/3250,H*.72/1860)*explode
 pos=pos*(1-explode)+(mob?.5:.657)*explode;py=py*(1-explode)+(mob?.64:.51)*explode
 camera.position.z=H/scale/(2*Math.tan(camera.fov*pi/360))}
 machine.scale.setScalar(zoom);machine.position.set((pos-.5)*W/scale,(.5-py)*H/scale+(intro?-30:(225-220*d)*zoom),-zoom*80*d)
 split(explode)
 for(let i=0;i<flowArcs.length;i++){
  let u=result.arcFlow[i*12+6],{curve,dot}=flowArcs[i];dot.visible=play&&Math.abs(u)>.00001
  dot.position.copy(curve.getPoint((100000+time*Math.sign(u)*Math.min(2,Math.abs(u)*4))%1))
 }
 if(micro.visible){
  machine.visible=false
  micro.position.set((mob?0:.085)*aspect*4600,-100,-550-(1-d)*12000)
  micro.rotation.set(-.15,-.175+.055*Math.cos(time*.9),-.08);camera.position.z=mob?5500:7650
 }
 renderer.render(scene,camera)
 if(!art){
  if(intro&&explode<.05){scaleRule();person(mob?W*.819:W*.813,(mob?.805:.843)*H,1800*scale)}
  if(play)guide(time)
  if(d>.92)pressure(time)
 }
 requestAnimationFrame(draw)
}
cv.onpointerdown=e=>{
 if(!ready)return;turnTo=null
 let x=e.clientX,y=e.clientY;cv.setPointerCapture(e.pointerId)
 down={x,y,a:angle,f:explode,mode}
}
cv.onpointermove=e=>{
 if(!down)return
 let x=e.clientX,y=e.clientY,dx=x-down.x,dy=y-down.y
 if(mode==='intro'){explode=clamp(down.f+dx/W*2.25,0,1);angle=down.a+dx/W*.7;ui('foot',explode>.03?'Red · unproven paths · drag back':'Drag right to separate')}
 if(mode==='tree'){turnTo=null;angle=down.a+dx*.012}
}
cv.onpointerup=e=>{
 if(!down)return
 let dx=e.clientX-down.x,dy=e.clientY-down.y,tap=Math.hypot(dx,dy)<14
 if(mode==='intro'&&tap){
 if(down.y>H*.54)start()
 else message('Upper assembly unsolved · drag right to separate')
 }
 if(down&&mode==='tree'&&tap){
  let twig=cast(down.x,down.y)
  if(twig)cut(twig.i,twig.k)
  else message('Tap a raised branch. Drag to see the other side.')
 }
 if(down&&mode==='skin'){
  const u=(down.x-W*(mob?.355:.48))/(mob?16:21),dyDots=down.y-H*(mob?.715:.79)-39
  if(tap&&Math.abs(dyDots)<22&&u>=-.8&&u<=7.8)stroke(clamp(rnd(u),0,7)-skin)
  else if(tap)sectionAt(e.clientY/H)
  else stroke(Math.abs(dx)>Math.abs(dy)?1:-1)
 }
 down=null;draw.last=0
}
cv.onpointercancel=()=>down=null
function paper(s){ui('details',s);if(!$('paper').open)$('paper').showModal();$('paper').scrollTop=0}
// Compute the contrasts only if someone opens the comparison.
let comparisons
function showContrasts(){
 if(!comparisons)comparisons=[true,false].map(fit=>contrast(g,table,fit))
 const i=mode==='skin'&&skin>0?skin+2:5
 paper('<h2>What moves the peak?</h2><p>Keep the heat law the same on both sides of each subtraction. Change the law to see which conclusion survives.</p><p class="row">'+button('weak','0.266')+button('delta','0.409 · fit')+button('strong','0.487')+'</p><div id="deltas" aria-live="polite"></div><p>These powers describe how much extra heat transfer comes with drag. They span nine CO₂ observations applied here to methane. Each row uses the same fork loss assumption of 0.6.</p><p><button id="backEvidence">Evidence and blind tests →</button></p>')
 const keys=['weak','delta','strong']
 const signed=n=>(n<0?'−':'+')+Math.abs(n).toFixed(1)
 function drawTable(key){
  for(let k of keys){$(k).classList.toggle('primary',k===key);$(k).setAttribute('aria-pressed',k===key)}
  const [a,b]=comparisons
  let rows=[0,1,2,...new Set([5,i,9].sort((a,b)=>a-b))]
  const cells=r=>'<td class="'+(r.outside?'grey':r[key]<0?'cool':'hot')+'">'+signed(r[key])+(r.outside?'*':'')+'</td>'
  const bracket=threshold.roots[keys.indexOf(key)].bracket
  const flip=bracket?'<p><b>Where it flips</b><br>For this heat law the two finishes tie if the model assumes '+bracket[0].toFixed(1)+' bar of loss with all feeds intact at 0.5 µm. Below that reference loss, 3.125 µm cools the wall. Above it, the wall gets hotter. The supply pressure stays fixed.</p>':''
  ui('deltas','<table class="compare"><tr><th>Change in K</th><th>Game</th><th>Direct</th></tr>'+rows.map(j=>'<tr><td>'+(['32 to 2 opposite','32 to 2 together','Opposite to 1'][j]||'0.5 to '+a[j].um+' µm')+'</td>'+cells(a[j])+cells(b[j])+'</tr>').join('')+'</table><p class="grey">* Outside the model range. Bulk methane exceeds 625 K. At 50 µm the direct flow also falls below half.</p><p><b>At 3.125 µm, '+(a[5][key]*b[5][key]<0?'even the sign changes.':'compare the two flow rates.')+'</b> The intact tree carries '+a[5].flow1.toFixed(2)+' kg/s in the game and '+b[5].flow1.toFixed(2)+' kg/s without the pressure adjustment. The constant temperature adjustment cancels in every difference.</p>'+flip+'<p>The first three rows use nearly polished grooves. The ring lets other feeds cover a cut. The remaining rows restore all 32 and change only the grain. The far end of that comparison relies on extrapolation.</p>')
 }
 $('backEvidence').onclick=()=>$('method').onclick()
 for(let k of keys)$(k).onclick=()=>drawTable(k)
 drawTable('delta')
}

$('close').onclick=()=>$('paper').close()
function sectionAt(f){
 let data=thermalMap(g,model,result.minShare,result.skin),i=clamp(rnd((1-f)*19),0,19),row=data.sections[i]
 paper('<h2>Section '+(i+1)+' of 20</h2><p>From lip to chamber. These walls use the direct estimate. The headline shifts the peak by '+result.offsetK.toFixed(1)+' K so the polished, intact model agrees with the parent. This table uses the game flow. The direct reading on the main page also removes the pressure adjustment and solves for flow again. Neither adjustment has experimental calibration.</p><table><tr><th>Position from throat</th><th>Bulk K</th><th>Wall K</th><th>bar</th></tr>'+data.sections.map((r,j)=>'<tr style="color:'+(j===i?ice:'inherit')+'"><td>'+r.z.toFixed(1)+' mm · '+r.count+'</td><td>'+rnd(r.bulk)+'</td><td>'+rnd(r.wall)+'</td><td>'+rnd(r.p)+'</td></tr>').join('')+'</table><p>Positive distances run towards the lip. Pressure here omits the tree. The same position appears twice at changes in channel count.</p>')
}
$('method').onclick=()=>{
 let raw=evaluate(g,table,mask,skin,.6,false,12)
 paper(`<h2>What keeps it cool?</h2>${table.geometry==='11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b'?'':'<p><b>Changed geometry.</b> Only live readings, section values and the two-row comparison reflect this edit. The text below records the original study.</p>'}<p>Calculated, not built. The original team balanced paths to the lip. That helps the feeds share flow. A continuous ring then joins all 32 before any of the 384 grooves. The pressure around that ring sets each share.</p>
 <p>With the parent baseline, losing 30 tips leaves 968 K if the pair is opposite. Keep two siblings and it is 986 K. One tip reaches 1,145 K. With all branches back, changing the grain from 0.5 to 50 µm adds about 111 K. Here the skin matters more than the first 30 cuts. Which matters more, the rough skin or the next cut? The game puts the cut first. The direct model puts the skin first. Both rough estimates go beyond the methane data. Even within range, moving to 3.125 µm cools one model and heats the other.</p>
 <p><button id="compare" class="primary">Compare the temperature changes →</button></p><h3>Two ways to read this cut</h3>
 <table><tr><th>Estimate</th><th>Peak K</th><th>kg/s</th><th>Loss, bar</th></tr><tr><td>Parent baseline</td><td>${rnd(result.peak)}</td><td>${result.mass.toFixed(2)}</td><td>${result.loss.toFixed(1)}</td></tr><tr><td>Direct model</td><td>${rnd(raw.peak)}</td><td>${raw.mass.toFixed(2)}</td><td>${raw.loss.toFixed(1)}</td></tr></table>
 <p>The intact direct model already exceeds the limit. To ask how much damage the original estimate could absorb, the game shifts all peaks by ${result.offsetK.toFixed(1)} K and multiplies jacket loss by ${result.jacketScale.toFixed(3)}. This matches 968 K and 86 bar at 0.5 µm by construction. Neither baseline has been validated.</p>
 <h3>Why a mirror can lose</h3><p>Roughness costs pressure but can also improve heat transfer. In <a href="https://www.osti.gov/servlets/purl/1819281#page=23" target="_blank">Searle et al., Table 5</a>, B2 measured Nu 557 where inserting rough friction gave 791. Nine CO₂ points give an exponent of 0.409 on the rough to smooth friction ratio. The band varies it from 0.266 to 0.487 and the assumed fork loss coefficient from 0.3 to 1.0. It excludes other uncertainties and extrapolates to methane. <a href="https://doi.org/10.1016/j.matdes.2025.113673" target="_blank">Gradl et al.</a> measured drag with many finishes. Their water tests cannot determine this heat exponent.</p>
 <h3>What the fit leaves out</h3><p>Feeding the rough friction factor straight into the smooth heat formula overstates heat transfer for all nine measurements. The handbook's stronger heat correction drops this model's raw whole peak from 1,088 to 1,045 K at fixed flow. A separate pressure and enthalpy calculation gave 990 K and 108.62 bar. The difference is larger than the numerical uncertainty. Neither method clears the blind checks.</p><p>The redraw search reached 888 K (860–948) at 104.49 bar, compared with 1,040 K for the deeper original at that loss. That substitutes a new combination of published side lengths. Restrict the search to two published square sections and the best is 71 K hotter than its comparator.</p><h3>Find the miss</h3><p>This is a separate fired methane channel. At which of four sites did the experiment put the hottest copper? Pick a distance to reveal the frozen prediction beside the measurements.</p><div id="probe" class="row"></div><div id="answer"></div><h3>Five blind comparisons</h3><p>None cleared every allowance. The <a target="_blank" href="https://disco.tangle.tools/posts/66b0814622f045f8fc45b24e858b2e93">frozen rules</a> preceded source access. The closest tee series missed by up to 264% on the straight path. Helium friction missed by 25.48% against 15%. Its heat data used a different normalization. The Haynes test lacks independent dimensions and heating. Four fired methane channels missed by up to 117 K and 43.5% on pressure. The panel estimate tied two different lifetimes.</p><h3>Limits</h3><p>Nonlinear network with 384 mouths, assumed junction coefficient 0.6, 125 bar available and 9.13 kg/s cap. Twenty 2D copper sections exchange heat with a CoolProp methane enthalpy march. The groove is drawn in three dimensions. The parent mesh supplies the assembly and explosion paths. Cuts use a reconstructed backing and illustrative frost. The red separation paths are unproven. Refining a 3D test changed the local loss from 0.237 to 0.163 bar, against 0.153 in the network. With sixteen shares in one jet the coarse test gave 32.6 bar against 21.9. The band also tests 1.85 times the final branch resistance with all other coefficients nominal. This covers the coarse local loss at equal flow. Jet behaviour at high flow and wall life remain unresolved. No public high-speed tree measurement was found. Grey marks bulk methane above 625 K or shares outside 0.5 to 1.05. Grain height illustrates equivalent sand size, not a surface scan. Motion shows flow direction at illustrative speed.</p><p>Geometry SHA-256<br><small style="overflow-wrap:anywhere">${table.geometry}</small></p>`)
 $('compare').onclick=showContrasts
 const sites=[52,85,119,152],prediction=[370.98,376.57,375.40,366.28],observed=[347.6,406.1,461.7,483.3]
 function reveal(i){
  testedProbe=i
  for(let j=0;j<4;j++)$('p'+j).classList.toggle('primary',i===j)
  let graph='<svg width="100%" viewBox="0 0 360 149" role="img" aria-label="Test estimate rises 348 to 483 K. Model ends at 366 K.">'
  for(let y of [350,400,450,500])graph+='<path d="M35 '+(520-y)*.74+'h300" stroke="#ffffff30"/><text x="0" y="'+((520-y)*.74+3)+'" fill="#aaa" font-size="11">'+y+'</text>'
  for(let [v,c] of [[prediction,ice],[observed,cpr]]){
   let points=v.map((k,j)=>[40+2.8*(sites[j]-52),(520-k)*.74])
   graph+='<polyline stroke="'+c+'" fill="none" stroke-width="2.4" points="'+points.join(' ')+'"/>'
   points.forEach(([x,y],j)=>graph+='<circle cx="'+x+'" cy="'+y+'" r="'+(i===j?5:3)+'" fill="'+c+'"/>')
  }
  ui('answer','<p><b>'+(i===3?'Yes.':'You chose '+sites[i]+' mm.')+' The hottest measured site was 152 mm.</b> The estimate from probes climbed 77 K after the second site. The model fell 10 K. At the last site it missed by 117 K, against 25 allowed.</p>'+graph+'</svg><table><tr><th>mm</th>'+sites.map(x=>'<th>'+x+'</th>').join('')+'</tr><tr style="color:'+cpr+'"><td>Probe estimate K</td>'+observed.map(x=>'<td>'+rnd(x)+'</td>').join('')+'</tr><tr style="color:'+ice+'"><td>Model K</td>'+prediction.map(x=>'<td>'+rnd(x)+'</td>').join('')+'</tr></table><p><a href="https://www.jstage.jst.go.jp/article/tastj/19/1/19_19.96/_pdf/-char/en" target="_blank">DLR, Fig. 11, S1</a>. Wall estimates read from the plot. Two interior prediction sites lie 1 mm earlier. A constant shift cannot fix the wrong slope.</p>')
  if(mode!=='intro')refresh()
 }
 ui('probe',sites.map((x,i)=>button('p'+i,x+' mm')).join(' '))
 sites.forEach((x,i)=>$('p'+i).onclick=()=>reveal(i))
 if(testedProbe!==null)reveal(testedProbe)

}
addEventListener('keydown',e=>{
 if(!ready||$('paper').open||e.target.tagName==='BUTTON'||(e.target.tagName==='INPUT'&&e.key!=='Enter'))return
 let k=e.key;if(k==="Enter")e.preventDefault()
 if(mode==='intro'&&k.startsWith('Arrow'))draw.last=0;if(mode==='intro'&&k.startsWith('Arrow'))explode=clamp(explode+(k==='ArrowRight'?.1:-.1),0,1);if(k==='Enter'&&mode==='intro')start()
 else if(k.toLowerCase()==='r')go('tree')
 else if(mode==='tree'){
  if(k==='ArrowLeft'||k==='ArrowRight'){do{focus=(focus+32+(k==='ArrowLeft'?-1:1))%32}while(!(mask>>>focus&1));angle=-(focus+.5)*tau/32;cv.focus()}
  if(k===' '){e.preventDefault();if(!(mask>>>focus&1)){while(!(mask>>>focus&1))focus=(focus+1)%32}cut(focus);do{focus=(focus+1)%32}while(!(mask>>>focus&1));angle=-(focus+.5)*tau/32;cv.focus()}
  if(k==='Enter')go('skin')
 }else if(mode==='skin'){if(k.startsWith('Arrow'))cv.focus();if(k==='ArrowUp'||k==='ArrowLeft')stroke(-1);if(k==='ArrowDown'||k==='ArrowRight')stroke(1);if(k==='Enter')sectionAt(.5)}
})
loading.then(()=>{ready=true; if(!['one','poster','surface'].includes(art))art=''
go(art==='surface'?'skin':art?'tree':'intro')
if(art){document.querySelectorAll('main>*:not(canvas)').forEach(x=>x.hidden=true);document.querySelectorAll('main>*:not(canvas)').forEach(x=>x.style.display='none');if(art==='one'||art==='poster'){mask=1<<15;refresh()}else dive=-2000}
requestAnimationFrame(draw)
}).catch(err=>{console.error(err);ui('copy','Unable to load geometry. '+err.message)})
