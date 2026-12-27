// Node 22. Original files in one folder, never edited.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto')
const dir=path.resolve(process.argv[2]||'inputs')
const files=['geometry.json','table.json','network.js','evaluate.js','shape.js']
const hashes=Object.fromEntries(files.map(x=>[x,crypto.createHash('sha256').update(fs.readFileSync(path.join(dir,x))).digest('hex')]))
const [g,t,net,ev,s]=files.map(x=>require(path.join(dir,x)))
if(hashes['geometry.json']!==t.geometry) throw Error('inputs changed')
const mask=Number(process.argv[3]||-2), K=.6, rho=427.3039524949241, f=.015, R=g.r[0]+10, n=g.count[0], pitch=2*Math.PI*R/n
const a=ev(g,t,mask,0,K,true,12),law=ev.cache.curves['0_true'].law
const b=net(g,mask,1,K,{sub:12,law})
if(!a.valid || JSON.stringify(a.arcFlow)!==JSON.stringify(b.arcFlow) || a.feeds[1]<=0)throw Error('mask unavailable')
const q=a.mouthShares.map(x=>x*g.mass/n),arc=a.arcFlow,tip=a.feeds.slice(0,2),parent=tip[0]+tip[1]
const mod=i=>(i+n)%n,area=d=>Math.PI*d*d/4
function dp(m,A,k){return k*m*Math.abs(m)/(2*rho*1e5*(A*1e-6)**2)}
const slot=q.map(m=>dp(m,g.slot*pitch,1)),ring=arc.map(m=>dp(m,area(g.ring),f*pitch/g.ring))
const P=q.map((m,i)=>g.supply-a.loss+law(a.mouthShares[i]).p+slot[i])
const err=Math.max(...P.map((p,i)=>Math.abs(p-P[(i+1)%n]-ring[i])))
if(err>1e-8)throw Error('ring inconsistency')
const idx=Array.from({length:24},(_,i)=>mod(i-6)),cuts=[377,17].map((i,j)=>({arc:i,pBar:P[i]-.5*ring[i],kgIn:arc[i]*(1-2*j)}))
const mouths=idx.map(i=>({id:i,kgOut:q[i],pBar:P[i]-slot[i]}))
const tree=s.tree(g).filter(e=>[16,32,33].includes(e.id))
function length(points){return points.slice(1).reduce((l,p,i)=>l+Math.hypot(...p.map((v,j)=>v-points[i][j])),0)}
const stub=tree[0].points.slice(-5)
const stubBar=dp(parent,area(g.tree[4]),f*length(stub)/g.tree[4])
const twigBar=tip.map((m,j)=>dp(m,area(g.tree[5]),f*length(tree[j+1].points)/g.tree[5]+K+1))
const parentBar=P[12]+twigBar[1]+stubBar
const out=mouths.reduce((v,m)=>v+m.kgOut,0)
const work={parent:stubBar*parent,twigs:twigBar.reduce((v,p,j)=>v+p*tip[j],0),
 ring:idx.reduce((v,i)=>v+ring[i]*arc[i]*(i===17?.5:1),.5*ring[377]*arc[377]),
 slot:idx.reduce((v,i)=>v+slot[i]*q[i],0)}
const lossBar=Object.values(work).reduce((x,y)=>x+y)/out
const byP=(parent*parentBar+cuts.reduce((v,x)=>v+x.kgIn*x.pBar,0)-mouths.reduce((v,x)=>v+x.kgOut*x.pBar,0))/out
if(Math.abs(lossBar-byP)>1e-8 || Math.abs(out-parent-cuts[0].kgIn-cuts[1].kgIn)>1e-10)throw Error('transfer')
console.log(JSON.stringify({mask,hashes,rho,n,pitch,R,g,network:{mass:a.mass,loss:a.loss,residual:a.residual,pResidual:a.pressureResidual,err,iterations:a.iterations},cuts,tip,parent,parentBar,stubBar,twigBar,mouths,out,work,lossBar,byP,paths:[stub,tree[1].points,tree[2].points]},null,2))
