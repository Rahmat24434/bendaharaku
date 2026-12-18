// Service worker Bendaharaku: dibuat oleh _src/build.py dari _src/sw.template.js
const VERSI = '7a7c74ebe8';
const CACHE = 'bendaharaku-' + VERSI;
const INTI = ["./", "assets/css/style.css?v=179aa43ca3", "assets/img/favicon.svg", "manifest.webmanifest", "assets/js/angka.js?v=e39c6fe309", "assets/js/pajak.js?v=d8827d98e4", "assets/js/perjadin-data.js?v=9b62a23dfa", "assets/js/perjadin.js?v=cb9a0f2193", "assets/js/pengadaan.js?v=6cbf440535", "assets/js/app.js?v=37749c4070", "assets/fonts/red-hat-display-latin-700-normal.woff2", "assets/fonts/red-hat-display-latin-800-normal.woff2", "assets/fonts/red-hat-mono-latin-500-normal.woff2", "assets/fonts/red-hat-text-latin-400-normal.woff2", "assets/fonts/red-hat-text-latin-500-normal.woff2", "assets/fonts/red-hat-text-latin-700-normal.woff2"];
const lingkup = new URL(self.registration.scope);

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(INTI.map((u) => new URL(u, lingkup).href))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('bendaharaku-') && k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== lingkup.origin || !url.pathname.startsWith(lingkup.pathname)) return;
  // halaman: jaringan dulu, simpanan bila luring
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((res) => {
      if (res.ok) { const salin = res.clone(); caches.open(CACHE).then((c) => c.put(req, salin)); }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then((r) => r || caches.match(new URL('./', lingkup).href))));
    return;
  }
  // aset berversi: simpanan dulu, lalu jaringan
  e.respondWith(caches.match(req).then((ada) => ada || fetch(req).then((res) => {
    if (res.ok && res.status === 200 && res.type === 'basic') { const salin = res.clone(); caches.open(CACHE).then((c) => c.put(req, salin)); }
    return res;
  })));
});
