const {thermalMap}=require('./thermal-map.js')

    const fs=require('fs'),g=require('./geometry.json'),model=require('../thermal-map.json'),runs=require('../thermal-cases.json')
    const id=require('crypto').createHash('sha256').update(fs.readFileSync(__dirname+'/geometry.json')).digest('hex')
    if(model.geometry!==id||runs.geometry!==id||runs.cases.some(c=>c.geometry!==id))throw Error('Geometry mismatch')
    const scores=runs.cases.filter(c=>c.split==='test').map(c=>{
      const s=thermalMap(g,model,c.share,c.ks,c.depth,c.heat)
      return {id:c.id,peak:s.peak,loss:s.loss,delta_K:s.peak-c.peak,relative_loss:s.loss/c.loss-1,extrapolated:s.extrapolated}
    })
    const report={geometry:id,scores,maxK:Math.max(...scores.map(s=>Math.abs(s.delta_K))),maxRel:Math.max(...scores.map(s=>Math.abs(s.relative_loss)))}
    fs.writeFileSync(__dirname+'/../thermal-scores.json',JSON.stringify(report,null,2)+'\n')
    console.log(report)
