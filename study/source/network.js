/* Cold feed and coupled annulus. Units kg/s, bar. See network.md.
 * Bits in mask are open outlets of the tree, ordered around the lip.
 * sub=1 collapses each set of 12 parallel grooves to one node.
 * sub=12 resolves all 384 mouths. No sealed sector boundaries. */
function network(g,mask,jacketBar=83,K=.6,options={}) {
  const {sub=1,rho=427.3039524949241,f=.015,mix=1,terminal=1,tol=1e-9,law=null}=options;
  const limbs=32, mouths=g.count[0], n=limbs*sub, head=g.supply-g.back;
  if(!(head>0 && g.mass>0 && mouths%n===0 && Number.isInteger(sub) && sub>=1 &&
       K>=0 && jacketBar>0 && rho>0 && f>0 && mix>=0 &&
       g.tree.length===6 && g.fork.length===5 && g.slot>0 && g.ring>0))
    throw Error('Unsupported feed network input');
  const open=[], zero=()=>Array(limbs).fill(0);
  for(let i=0;i<limbs;i++)if((mask>>>i)&1)open.push(i);
  if(!open.length)return {mass:0,loss:0,feeds:zero(),ring:zero(),shares:zero(),residual:0,
    pressureResidual:0,nominalLoss:Infinity,mouthShares:Array(mouths).fill(0),
    iterations:0,arcFlow:Array(n).fill(0),disconnected:true};
  const coef=(area,k)=>k/(2*rho*1e5*area**2);
  const section=d=>Math.PI*(d*.001)**2/4;
  // One symmetric centreline per level, shared with the render generator.
  const key=JSON.stringify(g);
  if(network.cache?.key!==key){
    const generate=typeof tree==='function'?tree:require('./shape.js').tree;
    const lengths=generate(g).filter(e=>!e.i).map(e=>
      e.points.slice(1).reduce((a,p,i)=>a+Math.hypot(...p.map((v,j)=>v-e.points[i][j])),0));
    network.cache={key,lengths};
  }
  const Rt=g.tree.map((d,i)=>{
    const length=network.cache.lengths[i];
    return (i===5?terminal:1)*coef(section(d),f*length/d+(i?K:0)+(i===5?mix:0));
  });
  const circum=2*Math.PI*(g.r[0]+10);
  const Rarc=coef(section(g.ring),f*circum/n/g.ring);
  const Rslot=coef(g.slot*circum*1e-6/n,1);
  const Rgroove=law?Rslot:jacketBar*(n/g.mass)**2+Rslot;

  // Independent variables are signed clockwise arc flows and open tip flows.
  // Every remaining flow is a linear combination fixed by continuity.
  const m=n+open.length, x=new Float64Array(m), trial=x.slice(), grad=x.slice();
  const matrix=new Float64Array(m*m), control=x.slice(), term=[];
  for(let i=0;i<n;i++) {
    term.push({r:Rarc,ix:[i],neg:false});
    const outlet=[i,(i+n-1)%n], k=open.indexOf(i/sub);
    if(k>=0)outlet.push(n+k);
    term.push({r:Rgroove,ix:outlet,neg:true});
  }
  for(let level=0;level<=5;level++) {
    let group=-1,exits;
    for(let k=0;k<open.length;k++) {
      let j=open[k]>>(5-level);
      if(j!==group){
        group=j; exits=[];
        term.push({r:Rt[level],ix:exits,neg:false});
      }
      exits.push(n+k);
    }
  }
  function potential(v,derivative) {
    if(derivative){grad.fill(0);matrix.fill(0)}
    let cost=0;
    for(let i=n;i<m;i++){cost-=head*v[i];if(derivative)grad[i]-=head}
    for(let t of term){
      const a=t.ix,l=a.length,s=t.neg?-1:1;
      let q=s*v[a[0]];
      for(let j=1;j<l;j++)q+=v[a[j]];
      const w=t.r*Math.abs(q);
      cost+=w*q*q/3;
      let dp=w*q,d=2*w;
      if(law && t.neg){
        const curve=law(Math.abs(q)*n/g.mass);
        dp+=Math.sign(q)*curve.p;
        d+=curve.slope*n/g.mass;
        cost+=curve.integral*g.mass/n;
      }
      if(derivative)for(let j=0;j<l;j++){
        let i=a[j],sg=j===0?s:1;
        grad[i]+=sg*dp;
        for(let h=0;h<l;h++)matrix[i*m+a[h]]+=d*sg*(h===0?s:1);
      }
    }
    return cost;
  }
  // Initial supply is uniform across open tips. Ring circulation chosen
  // to supply equal discharge at every outlet, with zero mean arc flow.
  let b=0,mean=0;
  for(let i=0;i<n;i++) {
    if(open.includes(i/sub))b+=g.mass/open.length;
    b-=g.mass/n; x[i]=b;mean+=b/n;
  }
  for(let i=0;i<n;i++)x[i]-=mean;
  x.fill(g.mass/open.length,n);
  // First constrain the sum of feed flows to the demand cap using
  // a single Lagrange multiplier. Release if the budget is insufficient.
  let iterations=0,err=Infinity,capped=true,nominalLoss;
  for(;iterations<60;iterations++){
    let cost=potential(x,true);
    let extra=0;
    if(capped)for(let j=n;j<m;j++)extra+=grad[j]/open.length;
    err=0;
    for(let j=0;j<m;j++)err=Math.max(err,Math.abs(grad[j]-(j>=n?extra:0)));
    if(err<tol){
      if(capped)nominalLoss=head+extra;
      if(!capped || extra<=0 || !law)break;
      capped=false;
      const initialScale=Math.sqrt(head/nominalLoss);
      for(let i=0;i<m;i++)x[i]*=initialScale;
      continue;
    }
    // Eliminate the ring before the tree. The small diagonal shift
    // regularizes the zero-circulation Hessian, never the residual.
    trial.set(grad);
    if(capped){control.fill(0); control.fill(1,n)}
    const A=matrix;
    for(let i=0;i<m;i++){
      let row=i*m;
      const d=A[row+i]+1e-9;
      for(let j=i+1;j<m;j++){
        const l=A[row+j]/d;
        if(!l)continue;
        trial[j]-=l*trial[i];
        if(capped)control[j]-=l*control[i];
        for(let h=j;h<m;h++)A[j*m+h]-=l*A[row+h];
      }
    }
    let slope=0;
    for(let i=m-1;i>=0;i--){
      let row=i*m;
      for(let h=i+1;h<m;h++){
        trial[i]-=A[row+h]*trial[h];
        if(capped)control[i]-=A[row+h]*control[h];
      }
      trial[i]/=A[row+i]+1e-9;
      if(capped)control[i]/=A[row+i]+1e-9;
    }
    if(capped){
      let numer=-g.mass,denom=0;
      for(let i=n;i<m;i++){numer+=x[i]-trial[i];denom+=control[i]}
      for(let i=0;i<m;i++)trial[i]+=numer/denom*control[i];
    }
    for(let i=0;i<m;i++)slope+=trial[i]*grad[i];
    let alpha=1;
    while(true){
      for(let i=0;i<m;i++)grad[i]=x[i]-alpha*trial[i];
      if(potential(grad,false)<=cost-.0001*alpha*slope+1e-11)break;
      alpha*=.5;
      if(alpha<1e-10)throw Error('Network descent failed');
    }
    x.set(grad);
  }
  if(!(err<tol))throw Error('Network pressure balance failed: '+err+' bar');
  let available=0;
  for(let i=n;i<m;i++)available+=x[i];
  const scale=capped?Math.min(1,Math.sqrt(head/nominalLoss)):1,mass=available*scale;
  const feeds=zero(),ring=zero(),shares=zero(),arcFlow=[],mouthShares=[];
  open.forEach((j,k)=>feeds[j]=x[n+k]*scale);
  for(let j=0;j<n;j++)arcFlow.push(x[j]*scale);
  let out=0;
  for(let j=0;j<n;j++){
    const k=j/sub;
    if(Number.isInteger(k))ring[k]=arcFlow[j];
    const q=arcFlow[(j+n-1)%n]-arcFlow[j]+(feeds[k]||0);
    out+=q;
    const share=q*n/g.mass;
    for(let i=0;i<mouths/n;i++)mouthShares.push(share);
    // A node exactly on a group boundary contributes half to each group.
    const a=Math.floor(k),t=k-a;
    if(t<=.5)shares[a]+=share/sub*(t===.5?.5:1);
    if(t>=.5)shares[(a+1)%limbs]+=share/sub*(t===.5?.5:1);
  }
  return {mass,loss:Math.min(head,nominalLoss),feeds,ring,shares,arcFlow,mouthShares,
    residual:Math.abs(out-mass)/mass,pressureResidual:err*scale**2,
    nominalLoss,iterations,disconnected:false};
}
if(typeof module!=='undefined'&&module.exports)module.exports=network;
