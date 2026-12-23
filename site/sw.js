/* UnLibrary — cache de visita repetida.
   Navegação: rede primeiro (site sempre novo), cache só se estiver offline.
   Catálogo leve e dados do livro: mostra o cache na hora e atualiza por trás.
   Capas e ícones do próprio site: cache primeiro.
   API e autenticação nunca passam pelo cache. EPUB/PDF: rede primeiro;
   só cai pro cache offline quando o leitor baixou o livro de propósito
   ("Baixar pra ler offline") e a rede falhou ou respondeu erro. */
const VERSAO = "unlibrary-2026-12-23.7";
const CACHE_OFFLINE = "unlibrary-offline-v1";
const ESSENCIAIS = ["/", "/catalogo-leve.json", "/favicon.ico", "/icon-192.png", "/icon-512.png"];

self.addEventListener("install", evento => {
  /* ativa sozinho na hora: ninguem precisa fechar aba nem clicar
     em nada pra cair na ultima versao */
  self.skipWaiting();
  evento.waitUntil(
    caches.open(VERSAO)
      .then(cache => cache.addAll(ESSENCIAIS.map(u => new Request(u, { cache: "no-store" }))).catch(() => {}))
  );
});

self.addEventListener("message", evento => {
  if (evento.data && evento.data.tipo === "atualizar-agora") self.skipWaiting();
});

self.addEventListener("activate", evento => {
  evento.waitUntil(
    caches.keys()
      .then(nomes => Promise.all(nomes.filter(n => n !== VERSAO && n !== CACHE_OFFLINE).map(n => caches.delete(n))))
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
  if (url.pathname === "/versao.json") return;
  if (/\.(epub|pdf)$/i.test(url.pathname)) {
    evento.respondWith(
      fetch(pedido)
        .then(resposta => resposta.ok ? resposta
          : caches.open(CACHE_OFFLINE).then(c => c.match(pedido))
              .then(guardado => guardado || resposta))
        .catch(() => caches.open(CACHE_OFFLINE).then(c => c.match(pedido))
          .then(guardado => guardado ||
            new Response("offline", { status: 503, statusText: "Sem conexão" })))
    );
    return;
  }

  if (pedido.mode === "navigate") {
    /* HTML sempre da rede, sem cache HTTP no caminho: abriu, ultima
       versao. Cache so se estiver offline ou a rede travar de vez;
       nesse caso a pagina confere a versao ao abrir e se atualiza
       sozinha, calada, assim que a rede voltar. */
    evento.respondWith(
      caches.match("/").then(cacheado => {
        const rede = fetch(pedido, { cache: "no-store" })
          .then(resposta => guardar(pedido, resposta))
          .catch(() => cacheado || fetch(pedido));
        if (!cacheado) return rede;
        const espera = new Promise(resolve =>
          setTimeout(() => resolve(cacheado), 3500));
        return Promise.race([rede, espera]);
      })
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


/* ---------- avisos com o app fechado (Web Push) ---------- */
self.addEventListener("push", evento => {
  let dados = {};
  try { dados = evento.data ? evento.data.json() : {}; } catch {}
  const titulo = dados.titulo || "UnLibrary";
  const opcoes = {
    body: dados.corpo || "Tem novidade na sua estante.",
    icon: "/icon-192.png",
    badge: "/icon-192.png",
    tag: dados.tag || "unlibrary",
    data: { url: dados.url || "/" },
  };
  evento.waitUntil(self.registration.showNotification(titulo, opcoes));
});

self.addEventListener("notificationclick", evento => {
  evento.notification.close();
  const destino = (evento.notification.data &&
    evento.notification.data.url) || "/";
  evento.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true })
      .then(janelas => {
        for (const janela of janelas) {
          if ("focus" in janela) {
            janela.navigate(destino).catch(() => {});
            return janela.focus();
          }
        }
        return self.clients.openWindow(destino);
      })
  );
});

self.addEventListener("pushsubscriptionchange", evento => {
  /* a assinatura trocou: avisa as janelas abertas pra reassinar */
  evento.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true })
      .then(janelas => janelas.forEach(j =>
        j.postMessage({ tipo: "push-assinatura-trocou" })))
  );
});
