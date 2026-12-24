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

  /* Conta: se há sessão salva, topo e rodapé mostram Minha conta. */
  var logado = false;
  try {
    for (var i = 0; i < localStorage.length; i++) {
      var chave = localStorage.key(i) || "";
      if (/^sb-.*-auth-token$/.test(chave) && localStorage.getItem(chave)) {
        logado = true;
        break;
      }
    }
  } catch (e) {}
  if (logado) {
    var linkConta = document.getElementById("link-conta");
    var linkCriar = document.getElementById("link-criar");
    if (linkConta) {
      linkConta.href = "/conta";
      linkConta.textContent = "Minha conta";
      linkConta.classList.add("logado");
    }
    if (linkCriar) linkCriar.remove();
    document.querySelectorAll("[data-rodape-deslogado]").forEach(function (a) {
      a.closest("li").hidden = true;
    });
    document.querySelectorAll("[data-rodape-logado]").forEach(function (a) {
      a.hidden = false;
    });
  }
})();
