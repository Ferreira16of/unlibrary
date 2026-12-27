/* Carregador da UnLibrary: externo de proposito.
   Inline, ele mudava de hash CSP a cada deploy (contem os nomes
   hashados dos bundles) e o navegador bloqueava o app inteiro.
   Os nomes vem de data-app/data-rotas/data-extras no index.html.
   Nome com hash do conteudo (carregador.<sha256-8>.js): mudou o
   arquivo, muda o nome e a referencia no index. Nunca editar no
   lugar: quem ja abriu tem o nome antigo em cache immutable. */
(function () {
  var modo = document.currentScript.dataset.modo;
  if (modo === "cabeca") {
/* Conta antes do paint: mesma logica de conta-cabeca.js (paginas
   estaticas), embutida aqui pra landing nao pagar outra requisicao
   no head. Mexeu num, mexe no outro. */
(function () {
  "use strict";
  var sessao = null;
  try { sessao = JSON.parse(localStorage.getItem("unlibrary-sessao")); } catch (e) {}
  if (!sessao || !sessao.user || !(sessao.access_token || sessao.refresh_token)) return;
  var raiz = document.documentElement;
  raiz.dataset.logado = "1";
  var avatar = "";
  try {
    var cache = JSON.parse(localStorage.getItem("unlibrary-avatar"));
    if (cache && cache.u === sessao.user.id && typeof cache.src === "string" &&
        /^(data:image\/|https:\/\/)/.test(cache.src) && !/["\\\s]/.test(cache.src)) {
      avatar = cache.src;
      raiz.style.setProperty("--avatar-cache", 'url("' + avatar + '")');
    }
  } catch (e) {}
  try {
    var folha = new CSSStyleSheet();
    folha.replaceSync(
      'html[data-logado="1"] #link-criar,' +
      'html[data-logado="1"] [data-rodape-deslogado],' +
      'html[data-logado="1"] .hero-acoes a[href="/criar-conta"]{display:none!important}' +
      'html[data-logado="1"] footer li:has(>a[data-rodape-logado]){display:list-item!important}' +
      'html[data-logado="1"] [data-rodape-logado]{display:inline!important}' +
      'html[data-logado="1"] #link-conta{font-size:0!important;line-height:0!important;' +
      'width:42px;height:42px;min-height:42px;padding:2px!important;flex:none!important;' +
      'border-radius:999px;overflow:hidden;background-color:var(--verde-fundo,#14532d);' +
      'background-image:var(--avatar-cache,none);background-size:cover;background-position:center}' +
      '@media(max-width:1024px){html[data-logado="1"] #link-conta{width:50px;height:50px}}' +
      '.botao-avatar{padding:2px!important;border-radius:999px;overflow:hidden;line-height:0}' +
      '.avatar-header{width:100%;height:100%;border-radius:50%;object-fit:cover;display:block}' +
      '*{-webkit-tap-highlight-color:transparent}'
    );
    document.adoptedStyleSheets = document.adoptedStyleSheets.concat(folha);
  } catch (e) {}
  function acertar() {
    var conta = document.getElementById("link-conta");
    if (conta && !conta.dataset.contaCerta) {
      conta.dataset.contaCerta = "1";
      conta.href = "/conta";
      conta.setAttribute("aria-label", "Minha conta");
      conta.title = "Minha conta";
      conta.classList.add("logado", "botao-avatar");
      if (!conta.querySelector("img")) {
        var img = document.createElement("img");
        img.className = "avatar-header";
        img.alt = "";
        img.src = avatar || "data:image/svg+xml;utf8,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2064%2064%27%3E%3Crect%20width=%2764%27%20height=%2764%27%20fill=%27%23e9e2d2%27/%3E%3Ccircle%20cx=%2732%27%20cy=%2725%27%20r=%2711%27%20fill=%27%23b9c4bb%27/%3E%3Cpath%20d=%27M10%2058c3-12%2012-17%2022-17s19%205%2022%2017Z%27%20fill=%27%23b9c4bb%27/%3E%3C/svg%3E";
        conta.textContent = "";
        conta.appendChild(img);
      }
    }
    var criar = document.getElementById("link-criar");
    if (criar) criar.remove();
    document.querySelectorAll('.hero-acoes a[href="/criar-conta"]').forEach(function (a) { a.remove(); });
    document.querySelectorAll("[data-rodape-deslogado]").forEach(function (a) {
      var li = a.closest("li");
      if (li) li.hidden = true; else a.hidden = true;
    });
    document.querySelectorAll("[data-rodape-logado]").forEach(function (a) { a.hidden = false; });
  }
  var observador = new MutationObserver(acertar);
  observador.observe(raiz, { childList: true, subtree: true });
  document.addEventListener("DOMContentLoaded", function () {
    acertar();
    observador.disconnect();
  });
})();

(function(){var p=location.pathname.replace(/^\//,"").split("/")[0];
var mapa={"":"inicio",entrar:"conta","criar-conta":"conta",confirmar:"conta",
moderacao:"admin",numeros:"admin",colecoes:"descoberta",colecao:"descoberta",
autor:"descoberta",paises:"descoberta",sobre:"descoberta",trilhas:"descoberta",
trilha:"descoberta",apoiar:"inicio"};
var pagina=mapa[p]||p;
if(p.charAt(0)==="@")pagina="leitor";
if(!/^(inicio|acervo|estante|livro|ler|conta|descoberta|listas|lista|pedidos|leitor|grupos|grupo|meu-kindle|admin)$/.test(pagina))pagina="inicio";
document.documentElement.dataset.paginaInicial=pagina;if(/^(apoiar|grupos|grupo|leitor|conta|estante|meu-kindle|sobre)$/.test(pagina)||p.charAt(0)==="@"){var l=document.createElement("link");l.rel="preload";l.as="script";l.href=document.currentScript.dataset.extras;document.head.appendChild(l);}})();
    return;
  }
/* CSS e JS por rota: inicio.css vem sempre; rotas.css e app.js carregam
   na hora fora da home e no desktop. Na home mobile, sob demanda
   (toque, tecla, rolagem ou ocioso), pra primeira tela pintar so com
   o essencial. Menu, tema e busca antes do app.js ficam na fila e
   acontecem assim que ele chega; navegar pra outra rota espera o
   rotas.css pra nao piscar sem estilo. */
(function () {
  var APP = document.currentScript.dataset.app, ROTAS = document.currentScript.dataset.rotas;
  var rota = location.pathname.replace(/\/$/, "") || "/";
  var naHome = rota === "/";
  var movel = matchMedia("(max-width:860px)").matches;
  var appPedindo = false, appPronto = false, rotasPedindo = false, rotasPronto = false;
  var fila = [], filaRotas = [];
  function carregarRotas(depois) {
    if (depois) filaRotas.push(depois);
    if (rotasPronto) { filaRotas.splice(0).forEach(function (f) { f(); }); return; }
    if (rotasPedindo) return;
    rotasPedindo = true;
    var l = document.createElement("link");
    l.rel = "stylesheet"; l.href = ROTAS;
    var fim = function () {
      if (rotasPronto) return;
      rotasPronto = true;
      filaRotas.splice(0).forEach(function (f) { f(); });
    };
    l.onload = fim; l.onerror = fim;
    setTimeout(fim, 1500);
    document.head.appendChild(l);
  }
  var destinoPendente = null;
  function carregarApp() {
    if (appPedindo) return;
    appPedindo = true;
    var s = document.createElement("script");
    s.src = APP;
    s.onload = function () {
      appPronto = true;
      fila.splice(0).forEach(function (f) { f(); });
    };
    s.onerror = function () {
      /* Bundle nao chegou (rede, cache velho, CSP): clique nenhum
         pode morrer na pagina. Navega de verdade pro destino. */
      if (destinoPendente) location.assign(destinoPendente);
    };
    document.body.appendChild(s);
  }
  var ROTAS_SPA = /^(\/(acervo|estante|listas|lista\/|grupos|grupo\/|pedidos|apoiar|entrar|criar-conta|conta|confirmar|admin|moderacao|numeros|clube|ler\/|leitor\/|@))/;
  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var alvo = e.target.closest && e.target.closest("#botao-menu,[data-tema-modo]");
    if (alvo && !appPronto) {
      e.preventDefault(); e.stopPropagation();
      fila.push(function () { alvo.click(); });
      carregarApp();
      return;
    }
    var a = e.target.closest && e.target.closest('a[href^="/"]');
    if (!a || a.target === "_blank" || a.hasAttribute("download")) return;
    var destino = a.getAttribute("href");
    if (!ROTAS_SPA.test(destino)) return;
    if (!appPronto && window.irParaRota) {
      /* Sem o app, o roteador inline so troca a URL e a pagina nao
         muda (avatar clicado e nada acontece). Segura o clique,
         chama o app e navega quando ele chegar; se nao chegar em
         5s, navegacao de verdade pro destino. */
      e.preventDefault(); e.stopPropagation();
      destinoPendente = destino;
      carregarRotas();
      fila.push(function () {
        destinoPendente = null;
        window.irParaRota(destino.replace(/^\//, ""));
      });
      carregarApp();
      setTimeout(function () {
        if (destinoPendente === destino) location.assign(destino);
      }, 5000);
      return;
    }
    carregarApp();
    if (!rotasPronto && window.irParaRota) {
      e.preventDefault(); e.stopPropagation();
      carregarRotas(function () { window.irParaRota(destino.replace(/^\//, "")); });
    }
  }, true);
  document.addEventListener("submit", function (e) {
    if (appPronto || e.target.id !== "form-busca-hero") return;
    e.preventDefault(); e.stopPropagation();
    var campo = document.getElementById("campo-hero");
    var q = campo ? campo.value.trim() : "";
    carregarRotas();
    fila.push(function () {
      if (window.irParaRota) window.irParaRota("acervo" + (q ? "?q=" + encodeURIComponent(q) : ""));
    });
    carregarApp();
  }, true);
  if (!naHome || !movel) { carregarRotas(); carregarApp(); return; }
  ["pointerdown", "keydown", "touchstart"].forEach(function (ev) {
    addEventListener(ev, carregarApp, { once: true, passive: true });
  });
  addEventListener("scroll", function () {
    if (scrollY > 240) carregarApp();
  }, { passive: true });
  addEventListener("popstate", function () {
    if (location.pathname !== "/") { carregarRotas(); carregarApp(); }
  });
  function ocioso() {
    /* Atraso de proposito: a hero pinta e fica interativa (links reais,
       menu/tema/busca na fila) antes do JS pesado; toque, tecla ou
       rolagem chamam na hora. */
    setTimeout(function () {
      if ("requestIdleCallback" in window) requestIdleCallback(carregarApp, { timeout: 2000 });
      else carregarApp();
    }, 4000);
    setTimeout(carregarRotas, 12000);
  }
  if (document.readyState === "complete") ocioso();
  else addEventListener("load", ocioso);
})();
})();
