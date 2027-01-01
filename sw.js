// Dùng khi mất mạng (GitHub Pages / localhost): giữ bản tool + dữ liệu gần nhất.
// Dữ liệu: hiện ngay bản đã lưu (nếu có) và cập nhật bản mới ở nền,
// tránh chờ mạng mỗi lần mở; mất mạng vẫn dùng bản đã lưu.
const CACHE = 'tool-tra-gop-v24';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(
    ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'].map(u => c.add(u).catch(() => {})))));
  self.skipWaiting();
});
self.addEventListener('activate', e => e.waitUntil(
  caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => clients.claim())));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.pathname.endsWith('data-web.json') || url.pathname.endsWith('data.js')
      || url.pathname.endsWith('data.json')) {
    e.respondWith(caches.open(CACHE).then(async cache => {
      const cached = await cache.match(e.request, {ignoreSearch: true});
      const network = fetch(e.request).then(r => {
        if (r.ok) cache.put(e.request, r.clone());
        return r;
      });
      if (cached && e.request.cache !== 'no-store' && e.request.cache !== 'reload') {
        // Ưu tiên bản mới nếu mạng trả nhanh; chậm quá 1,5 giây thì
        // hiện ngay bản đã lưu, bản mới cập nhật ở nền cho lần mở sau.
        const fresh = await Promise.race([
          network.catch(() => null),
          new Promise(res => setTimeout(() => res(null), 1500)),
        ]);
        if (fresh) return fresh;
        e.waitUntil(network.catch(() => {}));
        return cached;
      }
      return network;
    }));
    return;
  }
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});
