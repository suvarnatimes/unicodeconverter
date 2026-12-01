const CACHE_NAME = 'telugu-anu-v1';
const ASSETS = ['./', './index.html', './manifest.json', './tailwind.cdn.js'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)));
});

self.addEventListener('fetch', (e) => {
  e.respondWith(
    caches.match(e.request).then((cached) => cached || fetch(e.request))
  );
});
