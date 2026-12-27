/* UnLibrary — estado da conta antes do primeiro paint.
   Roda síncrono no <head> das páginas estáticas (na landing a mesma
   lógica vive no carregador.js, modo "cabeca", pra não custar uma
   requisição a mais). A sessão da casa fica em localStorage
   "unlibrary-sessao" (é o que o app.js lê); sem isto o header
   estático pintava Entrar/Criar conta pra quem já estava logado e
   só trocava quando o app chegava — no mobile da home, segundos
   depois. Aqui: marca html[data-logado] antes do body existir, a
   folha adotada esconde Criar conta/rodapé deslogado e desenha o
   círculo do avatar (com a foto em cache, quando há), e um observer
   acerta href/aria assim que o header é parseado. */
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
