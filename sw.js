"use strict";

/* INKSTONE · SERVICE WORKER
 * Caches the whole app shell on install so a visit with no signal still opens.
 * Bump CACHE_NAME whenever inkstone.html or its assets change — the new name
 * forces a fresh cache; the old one is dropped on activate. Forgetting to bump
 * it just means one extra visit before an update shows (the browser re-checks
 * this file, byte for byte, on every navigation), never a stuck app. */
var CACHE_NAME = "inkstone-v2";
var SHELL = [
  "./",
  "index.html",
  "inkstone.html",
  "mandarin_basics_wall_poster.html",
  "chart.umd.min.js",
  "manifest.webmanifest",
  "icons/icon-192.png",
  "icons/icon-512.png",
  "icons/maskable-512.png",
  "icons/apple-touch-icon.png",
  /* The poster's own typography. Subset to the characters it prints, so all
     sixteen faces together are smaller than a single photo — worth precaching
     rather than letting the wall reference fall back to a system CJK font,
     which on a non-Chinese machine may render Japanese glyph forms. */
  "fonts/noto-serif-sc-300.woff2",
  "fonts/noto-serif-sc-400.woff2",
  "fonts/noto-serif-sc-500.woff2",
  "fonts/noto-serif-sc-600.woff2",
  "fonts/noto-serif-sc-700.woff2",
  "fonts/noto-serif-sc-900.woff2",
  "fonts/cormorant-garamond-400.woff2",
  "fonts/cormorant-garamond-500.woff2",
  "fonts/cormorant-garamond-600.woff2",
  "fonts/cormorant-garamond-700.woff2",
  "fonts/jetbrains-mono-400.woff2",
  "fonts/jetbrains-mono-500.woff2",
  "fonts/jetbrains-mono-600.woff2",
  "fonts/inter-400.woff2",
  "fonts/inter-500.woff2",
  "fonts/inter-600.woff2"
];

self.addEventListener("install", function(e){
  e.waitUntil(caches.open(CACHE_NAME).then(function(cache){ return cache.addAll(SHELL); }));
  self.skipWaiting();
});

self.addEventListener("activate", function(e){
  e.waitUntil(
    caches.keys().then(function(names){
      return Promise.all(names.map(function(n){ return n!==CACHE_NAME ? caches.delete(n) : null; }));
    }).then(function(){ return self.clients.claim(); })
  );
});

/* Cache-first for the app shell — this is a static, offline-first tool with
   no live data to go stale. Anything not precached falls back to the network
   and, failing that, to whatever's already cached under the same URL. */
self.addEventListener("fetch", function(e){
  if(e.request.method!=="GET") return;
  e.respondWith(
    caches.match(e.request).then(function(cached){
      if(cached) return cached;
      return fetch(e.request).catch(function(){ return caches.match("inkstone.html"); });
    })
  );
});
