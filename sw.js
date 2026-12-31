/* Pronounce service worker: the app opens offline; audio files are kept once played (or all at once from Settings). */
const APP="pronounce-app-v15",AUDIO='pronounce-audio-v1';
const CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','audio/index.json','fonts/figtree-latin.woff2','fonts/naskh-arabic.woff2'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(APP).then(c=>c.addAll(CORE.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('pronounce-app-')&&k!==APP).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 /* the audio player asks for a byte range and the server answers 206, which can't be stored: ask for the whole file instead */
 if(/\/audio\/(w|s|p)\//.test(u.pathname)){
  e.respondWith(caches.open(AUDIO).then(c=>c.match(r).then(hit=>hit||fetch(r.url).then(res=>{if(res.status===200)c.put(r.url,res.clone());return res}))));return}
 /* page, index.json, icons: network first so updates arrive, cache when offline */
 /* fonts never change: cache first */
 if(/\/fonts\//.test(u.pathname)){e.respondWith(caches.match(r).then(hit=>hit||fetch(r)));return}
 /* on a slow connection, wait at most 3 s for the network, then open the saved copy (the network copy still updates the cache) */
 const net=fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(APP).then(c=>c.put(r,cp))}return res});
 const saved=()=>caches.match(r,{ignoreSearch:true}).then(m=>m||(r.mode==='navigate'?caches.match('index.html'):undefined));
 e.respondWith(new Promise(ok=>{let done=false;const t=setTimeout(()=>saved().then(m=>{if(m&&!done){done=true;ok(m)}}),3000);
  net.then(res=>{if(!done){done=true;clearTimeout(t);ok(res)}}).catch(()=>saved().then(m=>{if(!done){done=true;clearTimeout(t);ok(m||Response.error())}}))}));
});
