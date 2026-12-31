// Dùng khi mất mạng (GitHub Pages / localhost): giữ bản tool + dữ liệu gần nhất.
// Dữ liệu luôn ưu tiên bản mới từ mạng; mất mạng mới dùng bản đã lưu.
const CACHE = 'tool-tra-gop-v2';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(
    ['./', 'index.html', 'data.js', 'data-web.json'].map(u => c.add(u).catch(() => {})))));
  self.skipWaiting();
});
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.pathname.endsWith('data.js') || url.pathname.endsWith('data-web.json') || url.pathname.endsWith('data.json')) {
    e.respondWith(fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy));
      return r;
    }).catch(() => caches.match(e.request)));
    return;
  }
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});
