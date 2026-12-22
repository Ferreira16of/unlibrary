/* UnLibrary — cache de visita repetida.
   Navegação: rede primeiro (site sempre novo), cache só se estiver offline.
   Catálogo leve e dados do livro: mostra o cache na hora e atualiza por trás.
   Capas e ícones do próprio site: cache primeiro.
   API, autenticação e downloads (EPUB/PDF) nunca passam pelo cache. */
const VERSAO = "unlibrary-v1";
const ESSENCIAIS = ["/", "/catalogo-leve.json", "/favicon.ico", "/icon-192.png", "/icon-512.png"];

self.addEventListener("install", evento => {
  evento.waitUntil(
    caches.open(VERSAO)
      .then(cache => cache.addAll(ESSENCIAIS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", evento => {
  evento.waitUntil(
    caches.keys()
      .then(nomes => Promise.all(nomes.filter(n => n !== VERSAO).map(n => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

function guardar(pedido, resposta) {
  if (resposta && resposta.ok) {
    const copia = resposta.clone();
    caches.open(VERSAO).then(cache => cache.put(pedido, copia)).catch(() => {});
  }
  return resposta;
}

self.addEventListener("fetch", evento => {
  const pedido = evento.request;
  if (pedido.method !== "GET") return;
  const url = new URL(pedido.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith("/api/")) return;
  if (/\.(epub|pdf)$/i.test(url.pathname)) return;

  if (pedido.mode === "navigate") {
    evento.respondWith(
      fetch(pedido)
        .then(resposta => guardar(pedido, resposta))
        .catch(() => caches.match("/"))
    );
    return;
  }

  const atualizaPorTras =
    url.pathname === "/catalogo-leve.json" ||
    url.pathname.startsWith("/livro-dados/");

  if (atualizaPorTras) {
    evento.respondWith(
      caches.match(pedido).then(cacheado => {
        const rede = fetch(pedido)
          .then(resposta => guardar(pedido, resposta))
          .catch(() => cacheado);
        return cacheado || rede;
      })
    );
    return;
  }

  if (/\.(jpg|jpeg|png|ico|webp|svg|webmanifest|xml|txt)$/i.test(url.pathname)) {
    evento.respondWith(
      caches.match(pedido).then(cacheado =>
        cacheado || fetch(pedido).then(resposta => guardar(pedido, resposta))
      )
    );
  }
});
