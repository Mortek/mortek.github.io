const CACHE = 'mortek-5637efa1-ff3771b0';
const PRECACHE = [
  '/',
  '/index.html',
  '/games-and-apps.html',
  '/crypto-mining-tycoon.html',
  '/void-swarm.html',
  '/shadowrealm.html',
  '/shadowrealm-tos.html',
  '/shadowrealm-payment-policy.html',
  '/shadowrealm-privacy.html',
  '/books.html',
  '/music.html',
  '/about.html',
  '/blog.html',
  '/404.html',
  '/style.min.css?v=5637efa1',
  '/site.min.js?v=ff3771b0',
  '/favicon.svg',
  '/manifest.json',
  '/apple-touch-icon.png',
  '/icon-192.png',
  '/icon-512.png',
  '/books/profielfoto.webp',
  '/books/profielfoto.jpeg',
  '/books/book_covers/Stop_Overthinking.webp',
  '/books/book_covers/The_Stoic_Mind.webp',
  '/books/book_covers/Dopamine_Detox.webp',
  '/books/book_covers/The_Discipline_Blueprint.webp',
  '/books/book_covers/Wealth_Without_Permission.webp',
  '/books/book_covers/Read_People_Like_a_Book.webp',
  '/books/book_covers/Whole.webp'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      // 'reload' skips the browser's HTTP cache, so the new cache never starts with old files
      .then(c => c.addAll(PRECACHE.map(u => new Request(u, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Network first: a visitor gets what is on the server now, the cache is only for when the network fails.
// 'no-cache' makes the browser ask the server even when its own copy is still "fresh" (an unchanged file costs a 304).
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin || req.headers.has('range')) return;
  e.respondWith(
    fetch(req, { cache: 'no-cache' }).then(response => {
      if (response.status === 200 && response.type === 'basic') {
        const clone = response.clone();
        e.waitUntil(caches.open(CACHE).then(c => c.put(req, clone)));
      }
      return response;
    }).catch(() => caches.match(req)
      .then(hit => hit || caches.match(req, { ignoreSearch: true }))
      .then(hit => hit || (req.mode === 'navigate' ? caches.match('/404.html') : Response.error())))
  );
});
