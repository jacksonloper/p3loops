import {LoopIterator,loopToFloatEdges} from '../../src/utils/loopIterator.js';
import fs from 'fs';
const it=new LoopIterator(); const L=+process.argv[2]; const t0=Date.now();
for(let l=0;l<L;l++){ it._exploreNextLength(); console.error('length',l+1,'loops',it.loops.length,((Date.now()-t0)/1000).toFixed(1)+'s'); if(Date.now()-t0>240000) break; }
fs.writeFileSync('loops.json',JSON.stringify(it.loops.map(l=>loopToFloatEdges(l).map(e=>[e.from.side[0],e.from.t,e.to.side[0],e.to.t]))));
