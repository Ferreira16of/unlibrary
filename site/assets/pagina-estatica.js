/* Pagina unica do livro: quem abre /livro/<slug> (direto ou pelo
   link curto /l/) cai na mesma pagina do app que o acervo abre.
   A pagina estatica continua existindo pro Google e pra quem esta
   sem JavaScript, com o mesmo conteudo. */
(function () {
  var m = location.pathname.match(/^\/livro\/([^/]+)\/?$/);
  if (m && location.search.indexOf("estatica=1") === -1) {
    location.replace("/livro/" + m[1] + "?app=1");
    return;
  }
  /* Header identico ao padrao: marca a pagina atual no menu. */
  var atual = location.pathname.replace(/^\//, "").split("/")[0];
  var mapa = { livro: "acervo", autor: "acervo", genero: "colecoes",
               generos: "colecoes", colecao: "colecoes", trilha: "trilhas",
               paises: "colecoes", sobre: "sobre" };
  var alvo = mapa[atual] || atual || "inicio";
  document.querySelectorAll(".topo nav a[data-rota]").forEach(function (a) {
    if (a.dataset.rota === alvo) a.setAttribute("aria-current", "page");
  });
  document.querySelectorAll(".topo nav a:not([data-rota])").forEach(function (a) {
    var href = (a.getAttribute("href") || "").replace(/^\//, "").split("/")[0];
    if ((href || "inicio") === alvo) a.setAttribute("aria-current", "page");
  });
})();
/* UnLibrary — páginas estáticas: mesmo header, rodapé e tema do início.
   Menu, tema (claro/automático/escuro, salvo em unlibrary-tema) e estado
   da conta no topo e no rodapé, sem depender do app inteiro. */
(function () {
  "use strict";
  /* Menu mobile, avatar e toque nas paginas estaticas: mesma regra do
     CSS principal (o avatar nao depende de folha adotada de outra pagina). */
  try {
    var folhaMenu = new CSSStyleSheet();
    folhaMenu.replaceSync(`/* ===== Menu mobile, avatar e toque (2026-12-26) =====
   O avatar nao pode depender da folha adotada do carregador: sem ela o
   #link-conta herdava flex:1 1 140px e virava uma pilula verde larga.
   Aqui o tamanho fica no CSS principal. O tema vira controle segmentado
   de largura total, nao um retangulo solto encostado na direita. */
*{-webkit-tap-highlight-color:transparent}
.topo .botao-conta.botao-avatar{flex:none;width:42px;height:42px;min-height:42px;padding:2px;border-radius:999px;overflow:hidden;line-height:0;font-size:0}
.topo .botao-avatar .avatar-header{width:100%;height:100%;border-radius:50%;object-fit:cover;display:block}
@media(max-width:1024px){
  .topo nav{padding-bottom:calc(20px + env(safe-area-inset-bottom));overscroll-behavior:contain}
  .topo-acoes{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
  .topo-acoes .botao-pesquisa{order:1;flex:none;width:50px;height:50px}
  .topo-acoes .botao-apoiar{order:2;flex:1 1 120px;min-height:50px}
  .topo-acoes #link-conta{order:3}
  .topo-acoes #link-conta:not(.botao-avatar){flex:1 1 120px;min-height:50px}
  .topo-acoes .botao-conta.botao-avatar{width:50px;height:50px;min-height:50px}
  .topo-acoes #link-criar{order:4;flex:1 1 120px;min-height:50px}
  .topo-acoes .controle-tema{order:5;flex:1 1 100%;display:grid;grid-template-columns:repeat(3,1fr);gap:4px;margin-left:0;padding:4px;border-radius:14px}
  .topo-acoes .controle-tema button{width:auto;height:42px;border-radius:10px}
  html.menu-travado,html.menu-travado body{overflow:hidden}
}`);
    document.adoptedStyleSheets = document.adoptedStyleSheets.concat(folhaMenu);
  } catch (e) {}
  var topo = document.querySelector(".topo");
  var botaoMenu = document.getElementById("botao-menu");
  if (topo && botaoMenu) {
    botaoMenu.addEventListener("click", function () {
      var aberto = topo.classList.toggle("menu-aberto");
      document.documentElement.classList.toggle("menu-travado", aberto);
      botaoMenu.setAttribute("aria-expanded", String(aberto));
      botaoMenu.setAttribute("aria-label", aberto ? "Fechar menu" : "Abrir menu");
    });
    topo.querySelectorAll("nav a").forEach(function (a) {
      a.addEventListener("click", function () {
        topo.classList.remove("menu-aberto");
        document.documentElement.classList.remove("menu-travado");
        botaoMenu.setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && topo.classList.contains("menu-aberto")) {
        topo.classList.remove("menu-aberto");
        document.documentElement.classList.remove("menu-travado");
        botaoMenu.setAttribute("aria-expanded", "false");
        botaoMenu.focus();
      }
    });
    var leitura = topo.querySelector(".nav-leitura");
    var abrirLeitura = document.getElementById("nav-abrir-leitura");
    if (leitura && abrirLeitura) {
      var fecharLeitura = function () {
        leitura.classList.remove("aberto");
        abrirLeitura.setAttribute("aria-expanded", "false");
      };
      abrirLeitura.addEventListener("click", function () {
        var aberto = leitura.classList.toggle("aberto");
        abrirLeitura.setAttribute("aria-expanded", String(aberto));
      });
      document.addEventListener("click", function (e) {
        if (leitura.classList.contains("aberto") && !leitura.contains(e.target)) fecharLeitura();
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && leitura.classList.contains("aberto")) {
          fecharLeitura();
          abrirLeitura.focus();
        }
      });
    }
    var aoRolar = function () {
      topo.classList.toggle("rolado", window.scrollY > 8);
    };
    window.addEventListener("scroll", aoRolar, { passive: true });
    aoRolar();
  }

  function modoAtual() {
    try {
      var t = localStorage.getItem("unlibrary-tema");
      return t === "claro" || t === "escuro" ? t : "automatico";
    } catch (e) {
      return "automatico";
    }
  }
  function aplicarTema(modo) {
    if (modo === "automatico") {
      delete document.documentElement.dataset.tema;
      try { localStorage.removeItem("unlibrary-tema"); } catch (e) {}
    } else {
      document.documentElement.dataset.tema = modo;
      try { localStorage.setItem("unlibrary-tema", modo); } catch (e) {}
    }
    document.querySelectorAll("[data-tema-modo]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.temaModo === modo));
    });
  }
  aplicarTema(modoAtual());
  document.querySelectorAll("[data-tema-modo]").forEach(function (b) {
    b.addEventListener("click", function () { aplicarTema(b.dataset.temaModo); });
  });

  /* Conta: a sessão da casa é "unlibrary-sessao" (a mesma que o
     app.js lê e que o conta-cabeca.js já aplicou antes do paint).
     Antes isto procurava "sb-*-auth-token", chave que o app nunca
     grava, então página estática mostrava Entrar/Criar conta pra
     quem estava logado, pra sempre. */
  var sessaoSalva = null;
  try { sessaoSalva = JSON.parse(localStorage.getItem("unlibrary-sessao")); } catch (e) {}
  var logado = !!(sessaoSalva && sessaoSalva.user &&
                  (sessaoSalva.access_token || sessaoSalva.refresh_token));
  if (logado) {
    document.documentElement.dataset.logado = "1";
    var linkConta = document.getElementById("link-conta");
    var linkCriar = document.getElementById("link-criar");
    if (linkConta) {
      linkConta.href = "/conta";
      linkConta.setAttribute("aria-label", "Minha conta");
      linkConta.title = "Minha conta";
      linkConta.classList.add("logado", "botao-avatar");
      if (!linkConta.querySelector("img")) {
        var avatarCache = "";
        try {
          var cache = JSON.parse(localStorage.getItem("unlibrary-avatar"));
          if (cache && cache.u === sessaoSalva.user.id) avatarCache = cache.src || "";
        } catch (e) {}
        {
          var img = document.createElement("img");
          img.className = "avatar-header";
          img.alt = "";
          img.src = avatarCache || "data:image/svg+xml;utf8,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2064%2064%27%3E%3Crect%20width=%2764%27%20height=%2764%27%20fill=%27%23e9e2d2%27/%3E%3Ccircle%20cx=%2732%27%20cy=%2725%27%20r=%2711%27%20fill=%27%23b9c4bb%27/%3E%3Cpath%20d=%27M10%2058c3-12%2012-17%2022-17s19%205%2022%2017Z%27%20fill=%27%23b9c4bb%27/%3E%3C/svg%3E";
          linkConta.textContent = "";
          linkConta.appendChild(img);
        }
      }
    }
    if (linkCriar) linkCriar.remove();
    document.querySelectorAll('.hero-acoes a[href="/criar-conta"]').forEach(function (a) {
      a.remove();
    });
    document.querySelectorAll("[data-rodape-deslogado]").forEach(function (a) {
      var li = a.closest("li");
      if (li) li.hidden = true; else a.hidden = true;
    });
    document.querySelectorAll("[data-rodape-logado]").forEach(function (a) {
      a.hidden = false;
    });
  }
})();

/* Header atual: Estante aparente, Trilhas dentro de Minha leitura. */
(function(){
  document.querySelectorAll('.topo .nav-grupo > a[href="/trilhas"]').forEach(function(a){
    a.href='/estante'; a.dataset.rota='estante'; a.textContent='Estante';
  });
  document.querySelectorAll('.topo .nav-painel > a[href="/estante"]').forEach(function(a){
    a.href='/trilhas'; a.dataset.rota='trilhas';
    var nome=a.querySelector('.nav-item-nome'), desc=a.querySelector('.nav-item-desc');
    if(nome)nome.textContent='Trilhas';
    if(desc)desc.textContent='Caminhos de leitura com ordem e progresso';
  });
})();


/* Cards relacionados alinhados (2026-12-27): titulo reserva duas
   linhas e autor uma, pra grade nao desalinhar nem sobrar espaco. */
(function () {
  try {
    var folhaCards = new CSSStyleSheet();
    folhaCards.replaceSync(
      ".relacionados{align-items:stretch}" +
      ".rel-card{display:flex;flex-direction:column;height:100%;box-sizing:border-box}" +
      ".rel-card strong{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.4em}" +
      ".rel-card span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-height:1.45em}"
    );
    document.adoptedStyleSheets = document.adoptedStyleSheets.concat(folhaCards);
  } catch (e) {}
})();


/* PWA nas paginas estaticas: registra o service worker e confere a
   versao publicada (5 min e ao voltar pra aba). Achou versao nova
   com a pagina aberta, recarrega uma vez, calada, preservando
   rota, posicao e texto digitado — mesmo combinado do app. */
(function () {
  "use strict";
  var base = null, recarregando = false, ultimaTecla = 0, compondo = false;
  addEventListener("keydown", function () { ultimaTecla = Date.now(); }, true);
  addEventListener("compositionstart", function () { compondo = true; }, true);
  addEventListener("compositionend", function () { compondo = false; ultimaTecla = Date.now(); }, true);
  function campos() {
    return Array.prototype.slice.call(document.querySelectorAll("input,textarea,select"));
  }
  function chave(c, i) { return c.id || c.name || ("campo-" + i); }
  try {
    var salvo = JSON.parse(sessionStorage.getItem("unlibrary-retomar") || "null");
    if (salvo && salvo.rota === location.pathname + location.search + location.hash) {
      sessionStorage.removeItem("unlibrary-retomar");
      var textos = salvo.textos || {}, vezes = 0, mexeu = false;
      addEventListener("wheel", function () { mexeu = true; }, { passive: true, once: true });
      addEventListener("touchstart", function () { mexeu = true; }, { passive: true, once: true });
      var relogio = setInterval(function () {
        vezes++;
        campos().forEach(function (c, i) {
          var v = textos[chave(c, i)];
          if (v == null || c.type === "password" || c.type === "file") return;
          if (c.type === "checkbox" || c.type === "radio") c.checked = v;
          else if (c.value !== v) {
            c.value = v;
            c.dispatchEvent(new Event("input", { bubbles: true }));
            c.dispatchEvent(new Event("change", { bubbles: true }));
          }
        });
        if (!mexeu && salvo.y > 0 &&
            document.documentElement.scrollHeight > salvo.y + innerHeight / 2)
          window.scrollTo({ top: salvo.y, behavior: "instant" });
        if (vezes > 40) clearInterval(relogio);
      }, 250);
    }
  } catch (e) {}
  function recarregar(versao) {
    if (compondo || Date.now() - ultimaTecla < 1500) {
      setTimeout(function () { recarregar(versao); }, 3000);
      return;
    }
    recarregando = true;
    var textos = {};
    campos().forEach(function (c, i) {
      if (c.type === "password" || c.type === "file" || c.type === "hidden") return;
      if (c.type === "checkbox" || c.type === "radio") textos[chave(c, i)] = c.checked;
      else if (c.value) textos[chave(c, i)] = c.value;
    });
    try {
      sessionStorage.setItem("unlibrary-retomar", JSON.stringify({
        rota: location.pathname + location.search + location.hash,
        hash: location.pathname, y: window.scrollY, textos: textos }));
      sessionStorage.setItem("unlibrary-auto-atualizou",
        JSON.stringify({ versao: versao, quando: Date.now(), vezes: 1 }));
    } catch (e) {}
    location.reload();
  }
  function conferir() {
    if (recarregando || document.hidden || !navigator.onLine) return;
    fetch("/versao.json", { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.versao) return;
        if (base === null) { base = d.versao; return; }
        if (d.versao !== base) recarregar(d.versao);
      })
      .catch(function () {});
  }
  conferir();
  setInterval(conferir, 5 * 60 * 1000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) conferir(); });
  addEventListener("focus", conferir);
  addEventListener("online", conferir);
  addEventListener("pageshow", conferir);
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").then(function (reg) {
      var atualizar = function () { reg.update().catch(function () {}); };
      atualizar();
      setInterval(atualizar, 5 * 60 * 1000);
      document.addEventListener("visibilitychange", function () { if (!document.hidden) atualizar(); });
    }).catch(function () {});
  }
})();
