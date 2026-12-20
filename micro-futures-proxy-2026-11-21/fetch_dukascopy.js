// Download Dukascopy m1 bid bars (free, no key) month by month -> data/dk_<inst>_<YYYY-MM>.csv
const { getHistoricalRates } = require('dukascopy-node');
const fs = require('fs');
const inst = process.argv[2];
const start = new Date(Date.UTC(2023,0,1)), end = new Date(Date.UTC(2026,10,21));
(async()=>{
  for (let d=new Date(start); d<end; d=new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth()+1, 1))) {
    const nx = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth()+1, 1));
    const to = nx<end?nx:end;
    const tag = d.toISOString().slice(0,7);
    const f = `data/dk_${inst}_${tag}.csv`;
    if (fs.existsSync(f)) continue;
    for (let a=0;a<4;a++){
      try{
        const r = await getHistoricalRates({instrument:inst,dates:{from:d,to},timeframe:'m1',format:'json',volumes:true,batchSize:10,pauseBetweenBatchesMs:200});
        fs.writeFileSync(f, 'ts,open,high,low,close,volume\n'+r.map(x=>[x.timestamp,x.open,x.high,x.low,x.close,x.volume].join(',')).join('\n'));
        console.log(inst, tag, r.length); break;
      }catch(e){console.log('retry',inst,tag,e.message); await new Promise(s=>setTimeout(s,3000));}
    }
  }
  console.log('DONE',inst);
})();
