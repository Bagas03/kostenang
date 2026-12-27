/* Menyimpan berkas prototipe di perangkat, supaya tetap bisa dibuka tanpa internet setelah dibuka sekali. */
const SIMPAN = 'kostenang-1';
const BERKAS = [
  './', 'style.css', 'ikon.svg', 'kawung.svg', 'js/app.js', 'js/data.js', 'js/ikon.js', 'js/kamar.js',
  'js/layar.js', 'js/uji.js', 'font/jakarta-500.woff2', 'font/jakarta-600.woff2', 'font/jakarta-700.woff2',
  'font/jakarta-800.woff2', 'img/bata-a.webp', 'img/bata-c.webp', 'img/g2.webp', 'img/g3.webp', 'img/g4.webp',
  'img/g5.webp', 'img/g6.webp', 'img/g7.webp', 'img/g8.webp', 'img/hijau-c.webp', 'img/hijau.webp',
  'img/kamar360.webp', 'img/kunyit-a.webp', 'img/kunyit-c.webp', 'img/langit-a.webp', 'img/langit-b.webp',
  'img/melati.webp', 'img/polos-a.webp', 'img/polos-c.webp', 'img/sri-c.webp', 'img/sri.webp', 'img/ungu-a.webp',
  'img/ungu-b.webp'
];

addEventListener('install', e => e.waitUntil(
  caches.open(SIMPAN).then(c => c.addAll(BERKAS)).then(() => skipWaiting())));

addEventListener('activate', e => e.waitUntil(
  caches.keys().then(n => Promise.all(n.filter(x => x !== SIMPAN).map(x => caches.delete(x)))).then(() => clients.claim())));

/* Pakai simpanan dulu supaya cepat, sambil mengambil versi terbaru kalau ada internet. */
addEventListener('fetch', e => {
  const minta = e.request;
  if (minta.method !== 'GET' || !minta.url.startsWith(registration.scope)) return;
  const kunci = minta.mode === 'navigate' ? './' : minta;
  e.respondWith(caches.open(SIMPAN).then(async c => {
    const lama = await c.match(kunci, { ignoreSearch: true });
    const baru = fetch(minta).then(r => { if (r.ok) c.put(kunci, r.clone()); return r; });
    if (!lama) return baru;
    baru.catch(() => {});
    return lama;
  }));
});
