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
  var topo = document.querySelector(".topo");
  var botaoMenu = document.getElementById("botao-menu");
  if (topo && botaoMenu) {
    botaoMenu.addEventListener("click", function () {
      var aberto = topo.classList.toggle("menu-aberto");
      botaoMenu.setAttribute("aria-expanded", String(aberto));
      botaoMenu.setAttribute("aria-label", aberto ? "Fechar menu" : "Abrir menu");
    });
    topo.querySelectorAll("nav a").forEach(function (a) {
      a.addEventListener("click", function () {
        topo.classList.remove("menu-aberto");
        botaoMenu.setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && topo.classList.contains("menu-aberto")) {
        topo.classList.remove("menu-aberto");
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
        if (avatarCache) {
          var img = document.createElement("img");
          img.className = "avatar-header";
          img.alt = "";
          img.src = avatarCache;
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
