/// <reference lib="webworker" />
/** Service worker (SPEC 005): telepíthetőség és a nyilvános naptár olvasása hálózat nélkül. */
import { strategia, valasz } from "./strategia";

declare const self: ServiceWorkerGlobalScope;
declare const __VERZIO__: string;
const TAR = `rn-${__VERZIO__}`;

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(TAR).then((t) => t.addAll(["/index.html", "/manifest.webmanifest"])));
  void self.skipWaiting();
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches
      .keys()
      .then((nevek) => Promise.all(nevek.filter((n) => n !== TAR).map((n) => caches.delete(n))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (e) => {
  const mod = strategia(new URL(e.request.url), e.request.method, e.request.mode, self.location.origin);
  if (!mod) return;
  e.respondWith(caches.open(TAR).then((tar) => valasz(mod, e.request, tar, (r) => fetch(r))));
});
