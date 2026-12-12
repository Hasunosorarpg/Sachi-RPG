// 汎用RPGメーカー：オフラインでも開けるようにするための仕組み（試作版 __VER__ / __HASH__）
const CACHE='rpgmaker-__VER__-__HASH__';
const SHELL=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','icon-maskable-512.png','apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k.startsWith('rpgmaker-')).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  // 本体：ネットにつながっていれば最新を取り、つながらなければ保存しておいたものを使う
  if(r.mode==='navigate'||(u.origin===location.origin&&/index\.html$|\/$/.test(u.pathname))){e.respondWith(fetch(u.origin===location.origin?u.href.split('#')[0]:r,{cache:'no-cache',credentials:'same-origin'}).then(res=>{if(!res.ok)throw 0;const cp=res.clone();caches.open(CACHE).then(c=>c.put('index.html',cp));return res}).catch(()=>caches.match('index.html').then(x=>x||caches.match('./'))));return}
  // フォント：一度取ったら保存して使い回す
  if(/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){e.respondWith(caches.open('rpgmaker-fonts').then(c=>c.match(r).then(x=>x||fetch(r).then(res=>{c.put(r,res.clone());return res}))));return}
  if(u.origin===location.origin)e.respondWith(caches.match(r).then(x=>x||fetch(r)));
});
