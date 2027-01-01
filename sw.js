const CACHE_NAME = 'wordup-pwa-batch26-31-20270101-r2';
const APP_FILES = ['./', './index.html', './manifest.webmanifest', './wordup.svg', './apple-touch-icon.png', './icon-192.png', './icon-512.png', './maskable-512.png', './dictionary-extra.js'];
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(APP_FILES.map(url => new Request(url, { cache: 'reload' })))));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('wordup-') && key !== CACHE_NAME).map(key => caches.delete(key)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || new URL(request.url).origin !== self.location.origin) return;
  const save = response => {
    if (response.ok) {
      const copy = response.clone();
      caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
    }
    return response;
  };
  if (request.mode === 'navigate') {
    // страница: сначала сеть (свежая версия), без сети — из кэша
    event.respondWith(fetch(request, { cache: 'no-cache' }).then(save).catch(() => caches.match(request).then(hit => hit || caches.match('./index.html'))));
    return;
  }
  event.respondWith(caches.match(request).then(hit => hit || fetch(request).then(save)));
});

self.addEventListener('message', event => {
  if (event.data === 'skip-waiting') self.skipWaiting();
});
