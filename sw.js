"use strict";

/* INKSTONE · SERVICE WORKER
 * Precaches the whole app shell on install, so a visit with no signal still
 * opens, then answers every same-origin GET stale-while-revalidate: the cached
 * copy is served at once and the same URL is re-fetched in the background to
 * refresh it. A deploy therefore shows on the second visit after it, whether or
 * not CACHE_NAME was bumped.
 *
 * That was not true before, although this comment said it was. Cache-first
 * with no revalidation meant a deploy that left this file byte-identical never
 * reached an installed copy at all. And even a bumped deploy could precache the
 * OLD page, because install read through the HTTP cache and GitHub Pages sends
 * max-age=600. Both were reproduced against a local copy (audit, 2026-09-24).
 *
 * Still bump CACHE_NAME when SHELL itself changes, so a new file is precached
 * for offline use before the first visit that needs it; the old cache is
 * dropped on activate. */
var CACHE_NAME = "inkstone-v3";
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
  /* cache:"reload" goes to the network, never the HTTP cache */
  e.waitUntil(caches.open(CACHE_NAME).then(function(cache){
    return cache.addAll(SHELL.map(function(u){ return new Request(u, { cache:"reload" }); }));
  }));
  self.skipWaiting();
});

self.addEventListener("activate", function(e){
  e.waitUntil(
    /* Only this app's caches: every app on talon270.github.io shares one CacheStorage, and deleting the rest took their offline copies with it. */
    caches.keys().then(function(names){
      return Promise.all(names.map(function(n){ return n!==CACHE_NAME && n.indexOf("inkstone-")===0 ? caches.delete(n) : null; }));
    }).then(function(){ return self.clients.claim(); })
  );
});

/* Stale-while-revalidate. The background fetch uses cache:"no-cache", so it
   asks the server even inside GitHub Pages' ten-minute max-age (a 304 costs
   almost nothing). Offline, the refresh fails quietly and the cached copy has
   already answered; a page that was never cached falls back to the app. */
self.addEventListener("fetch", function(e){
  if(e.request.method!=="GET" || new URL(e.request.url).origin!==self.location.origin) return;
  var refresh = fetch(e.request.url, { cache:"no-cache" });
  /* ponytail: rewrites the cached copy on every visit even after a 304 — about
     1.7 MB of disk writes per app open. Compare ETags first if that ever shows. */
  e.waitUntil(refresh.then(function(res){
    if(!res || !res.ok) return;
    var copy = res.clone();
    return caches.open(CACHE_NAME).then(function(cache){ return cache.put(e.request, copy); });
  }).catch(function(){}));
  e.respondWith(
    caches.match(e.request).then(function(cached){
      return cached || refresh.catch(function(){
        return e.request.mode==="navigate" ? caches.match("inkstone.html") : Response.error();
      });
    })
  );
});
