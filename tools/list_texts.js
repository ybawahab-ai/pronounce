// list every text the app plays, using the page's own data
const fs=require('fs');const src=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const body=src.replace(/^\s*\{/,'').replace(/\}\s*$/,'');
const cut=body.indexOf('/* ---------- storage');
const data=new Function(body.slice(0,cut)+';return {UNITS,TEST_PAIRS,PARAGRAPH,SOUNDS};')();
const T=new Set();
const add=t=>t&&T.add(t);
data.UNITS.forEach(u=>{(u.pairs||[]).flat().forEach(add);(u.hear||[]).forEach(it=>{if(Array.isArray(it))it.forEach(add);else if(!it.noaudio)add(it.play)});(u.say||[]).forEach(x=>add(typeof x==='string'?x:x.t));(u.use||[]).forEach(add)});
data.TEST_PAIRS.flat().forEach(add);data.SOUNDS.forEach(s=>s.ex.forEach(add));
const idx=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const miss=[...T].filter(t=>!idx[t]);
const words=miss.filter(t=>!/[.?!]$/.test(t)),sents=miss.filter(t=>/[.?!]$/.test(t));
console.log(JSON.stringify({words,sentences:sents,all:[...T].length}));
