/* FloodGuard AI Pro — service worker (prepared, not tested live).
 * Cache-first for the app shell, network-first for live weather / risk
 * data (never serve a stale prediction as if it were live).
 * NOTE: Streamlit Cloud serves the app; registering this worker needs
 * the manifest + worker to be served from the same origin as the app.
 * For the Streamlit deployment, the PWA path is: deploy the app behind
 * a small static host / Cloudflare Pages wrapper that serves manifest +
 * worker + an install page linking to the Streamlit app, OR use the
 * Bubblewrap TWA route in apk-build.sh. See pwa/README.md.
 */
const CACHE = "floodguard-v1";
const SHELL = ["/", "/manifest.json", "/icon-192.png", "/icon-512.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).catch(() => {}));
  self.skipWaiting();
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  // Live data must never be served stale.
  if (url.pathname.includes("/_stcore/") || url.hostname.includes("open-meteo")) {
    return; // let the network handle it
  }
  e.respondWith(
    caches.match(e.request).then((hit) => hit || fetch(e.request))
  );
});
