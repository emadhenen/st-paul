const V='stpaul-v1';
const FILES=["./", "index.html", "data.json", "manifest.json", "icons/icon-192.png", "icons/icon-512.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||/\.pdf$/.test(e.request.url))return;
 const u=new URL(e.request.url);const fresh=e.request.mode==='navigate'||(u.origin===location.origin&&/(\/|index\.html|data\.json|manifest\.json)$/.test(u.pathname));
 const put=res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(V).then(c=>c.put(e.request,cp))}return res};
 if(fresh){e.respondWith(fetch(e.request,{cache:'no-store'}).then(put).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html'))));return}
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request).then(put).catch(()=>caches.match('index.html'))))});
