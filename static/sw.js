"use strict";
/* Service worker de Rastreo de Picaduras.
   - Guarda solo la interfaz (HTML, CSS, JS, fuentes, íconos) para abrir rápido y mostrar la pantalla de
     emergencia sin conexión.
   - NUNCA guarda respuestas de /api/ ni fotos: los datos de salud no quedan en el caché del dispositivo. */
const CACHE = "rp-interfaz-v5";
const INTERFAZ = [
  "/", "/index.html", "/offline.html", "/app.css", "/app.js", "/avatares.js", "/legal.js",
  "/privacidad.html", "/terminos.html", "/como-funciona.html", "/icono.svg", "/manifest.webmanifest",
  "/iconos/icono-192.png", "/iconos/icono-512.png",
  "/fuentes/bricolage-grotesque-latin-600-normal.woff2", "/fuentes/bricolage-grotesque-latin-700-normal.woff2",
  "/fuentes/bricolage-grotesque-latin-800-normal.woff2", "/telarana.svg",
  "/fuentes/nunito-latin-400-normal.woff2", "/fuentes/nunito-latin-700-normal.woff2",
  "/fuentes/nunito-latin-800-normal.woff2", "/fuentes/nunito-latin-900-normal.woff2",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(INTERFAZ)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys()
    .then((claves) => Promise.all(claves.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.startsWith("/api/")) return;

  if (e.request.mode === "navigate") {
    // Páginas: siempre la versión más nueva; sin conexión, la pantalla de emergencia
    e.respondWith((async () => {
      try {
        return await fetch(e.request);
      } catch (_) {
        // La app necesita internet; las páginas informativas pueden mostrarse desde el caché
        const esApp = url.pathname === "/" || url.pathname === "/index.html";
        const guardada = esApp ? null : await caches.match(e.request, { ignoreSearch: true });
        return guardada || caches.match("/offline.html");
      }
    })());
    return;
  }
  // Recursos de la interfaz: red primero y caché como respaldo
  e.respondWith(fetch(e.request).then((resp) => {
    if (resp.ok && INTERFAZ.includes(url.pathname)) {
      const copia = resp.clone();
      caches.open(CACHE).then((c) => c.put(e.request, copia));
    }
    return resp;
  }).catch(() => caches.match(e.request)));
});
