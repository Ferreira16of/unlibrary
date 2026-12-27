/* UnLibrary — cache de visita repetida.
   Restaurado em 2026-12-27.4: entre 24/12 e 27/12 este arquivo ficou
   so com a linha da VERSAO (sem fetch/push/sync) e ninguem percebeu.
   Regra de sincronia: HTML e asset sem hash sempre da rede primeiro;
   so arquivo com hash no nome (imutavel) pode vir do cache. Assim um
   deploy nunca mistura HTML novo com CSS/JS velho, nem o contrario.
   Navegação: rede primeiro (site sempre novo), cache só se estiver offline.
   Catálogo leve e dados do livro: mostra o cache na hora e atualiza por trás.
   Capas e ícones do próprio site: cache primeiro.
   API e autenticação nunca passam pelo cache. EPUB/PDF: rede primeiro;
   só cai pro cache offline quando o leitor baixou o livro de propósito
   ("Baixar pra ler offline") e a rede falhou ou respondeu erro. */
const VERSAO = "unlibrary-2026-12-27.6";
const CACHE_OFFLINE = "unlibrary-offline-v1";
const ESSENCIAIS = ["/", "/catalogo-leve.json", "/favicon-v2.ico", "/icon-192-v2.png", "/icon-512-v2.png"];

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
  if (url.pathname === "/versao.json" || url.pathname === "/sw.js") return;
  if (/\.(epub|pdf)$/i.test(url.pathname)) {
    evento.respondWith(
      fetch(pedido)
        .then(resposta => resposta.ok ? resposta
          : caches.open(CACHE_OFFLINE).then(c => c.match(pedido))
              .then(guardado => guardado || resposta))
        .catch(() => caches.open(CACHE_OFFLINE).then(c => c.match(pedido))
          .then(guardado => guardado ||
            new Response(
              "Você está sem conexão e este livro ainda não foi baixado pra ler offline. " +
              "Quando a internet voltar, ele abre normalmente.",
              { status: 503, statusText: "Sem conexão",
                headers: { "Content-Type": "text/plain; charset=utf-8" } })))
    );
    return;
  }

  if (pedido.mode === "navigate") {
    /* HTML sempre da rede, sem cache HTTP no caminho: abriu, ultima
       versao. Cache so se estiver offline ou a rede travar de vez;
       nesse caso a pagina confere a versao ao abrir e se atualiza
       sozinha, calada, assim que a rede voltar. */
    evento.respondWith(
      caches.match(pedido).then(cacheado => {
        const rede = fetch(pedido, { cache: "no-store" })
          .then(resposta => guardar(pedido, resposta))
          .catch(() => cacheado || caches.match("/"));
        /* sem corrida com cache: HTML velho nunca aparece tendo rede.
           Cache de navegacao e so pra offline de verdade. */
        return rede;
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

  /* asset com hash no nome e imutavel: cache primeiro, pra sempre.
     O nome muda quando o conteudo muda, entao nunca dessincroniza. */
  if (/\.[0-9a-f]{8}\.(js|css|woff2|webp)$/i.test(url.pathname)) {
    evento.respondWith(
      caches.match(pedido).then(cacheado =>
        cacheado || fetch(pedido).then(resposta => guardar(pedido, resposta))
      )
    );
    return;
  }

  /* JS/CSS sem hash (legado: carregador.js, conta-cabeca.js,
     pagina-estatica.js): rede primeiro, cache so offline. Editar
     esses arquivos no lugar e proibido — nome novo com hash. */
  if (/\.(js|css)$/i.test(url.pathname)) {
    evento.respondWith(
      fetch(pedido, { cache: "no-store" })
        .then(resposta => guardar(pedido, resposta))
        .catch(() => caches.match(pedido))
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
    icon: "/icon-192-v2.png",
    badge: "/icon-192-v2.png",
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

/* ---------- sincronização da leitura com o app fechado ----------
   Background Sync: a página guarda as alterações pendentes numa
   fila no IndexedDB (unlib-sync) junto da sessão; quando a rede
   volta, o navegador acorda este worker e ele envia a fila mesmo
   sem aba aberta. Sem suporte a Background Sync, a fila sobe na
   próxima abertura do site/PWA — nunca some. */
function syncDb() {
  return new Promise((resolve, reject) => {
    const pedido = indexedDB.open("unlib-sync", 1);
    pedido.onupgradeneeded = () => {
      const db = pedido.result;
      if (!db.objectStoreNames.contains("fila")) db.createObjectStore("fila", { keyPath: "chave" });
      if (!db.objectStoreNames.contains("sessao")) db.createObjectStore("sessao", { keyPath: "id" });
    };
    pedido.onsuccess = () => resolve(pedido.result);
    pedido.onerror = () => reject(pedido.error);
  });
}
async function syncLoja(nome, modo, acao) {
  const db = await syncDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(nome, modo);
    const pedido = acao(tx.objectStore(nome));
    tx.oncomplete = () => resolve(pedido ? pedido.result : undefined);
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error);
  });
}
async function syncRenovar(sessao) {
  const r = await fetch(sessao.supa_url + "/auth/v1/token?grant_type=refresh_token", {
    method: "POST",
    headers: { apikey: sessao.supa_key, "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: sessao.refresh_token }),
  });
  if (!r.ok) return null;
  const dados = await r.json();
  const nova = { ...sessao, access_token: dados.access_token,
    refresh_token: dados.refresh_token, expires_at: dados.expires_at };
  await syncLoja("sessao", "readwrite", loja => loja.put(nova)).catch(() => {});
  /* a página aberta também precisa da sessão nova */
  const janelas = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
  janelas.forEach(j => j.postMessage({ tipo: "unlib-sincronizar" }));
  return nova;
}
async function syncEnviarFila() {
  let sessao = await syncLoja("sessao", "readonly", loja => loja.get("atual")).catch(() => null);
  if (!sessao || !sessao.access_token) return;
  const itens = ((await syncLoja("fila", "readonly", loja => loja.getAll()).catch(() => [])) || [])
    .filter(i => i.user_id === sessao.user_id)
    .sort((a, b) => a.quando - b.quando);
  for (const item of itens) {
    const montar = () => fetch(sessao.supa_url + item.caminho, {
      method: item.metodo,
      headers: { apikey: sessao.supa_key,
        Authorization: "Bearer " + sessao.access_token,
        "Content-Type": "application/json", Prefer: item.prefer },
      body: item.corpo != null ? JSON.stringify(item.corpo) : undefined,
    });
    let resposta = await montar(); /* sem rede: rejeita e o navegador tenta de novo */
    if (resposta.status === 401) {
      const nova = await syncRenovar(sessao);
      if (!nova) throw new Error("sessao vencida");
      sessao = nova;
      resposta = await montar();
    }
    if (resposta.ok || resposta.status === 404 ||
        (resposta.status >= 400 && resposta.status < 500 &&
         resposta.status !== 429)) {
      await syncLoja("fila", "readwrite", loja => loja.delete(item.chave)).catch(() => {});
    } else {
      throw new Error("sync adiado: " + resposta.status);
    }
  }
}
self.addEventListener("sync", evento => {
  if (evento.tag === "unlib-sync") evento.waitUntil(syncEnviarFila());
});
