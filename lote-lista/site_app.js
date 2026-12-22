"use strict";
/* UnLibrary — coleção editada pela casa. A busca enxerga só os livros
   da coleção; cada livro tem página própria rica em informações. */
const SUPA_URL = "__SUPA_URL__";
const SUPA_KEY = "__SUPA_KEY__";

const $ = s => document.querySelector(s);
let CATALOGO = [];
let rotaAtual = "inicio";

/* ---------- tema ---------- */
const MODOS_TEMA = ["automatico", "escuro", "claro"];
const ROTULOS_TEMA = { automatico: "Automático", escuro: "Escuro", claro: "Claro" };
function modoTemaAtual() {
  try {
    const salvo = localStorage.getItem("unlibrary-tema");
    return MODOS_TEMA.includes(salvo) ? salvo : "automatico";
  } catch { return "automatico"; }
}
function aplicarTema(modo) {
  if (modo === "automatico") delete document.documentElement.dataset.tema;
  else document.documentElement.dataset.tema = modo;
  try {
    if (modo === "automatico") localStorage.removeItem("unlibrary-tema");
    else localStorage.setItem("unlibrary-tema", modo);
  } catch {}
  $("#rotulo-tema").textContent = ROTULOS_TEMA[modo];
}
$("#botao-tema").addEventListener("click", () => {
  const proximo = MODOS_TEMA[(MODOS_TEMA.indexOf(modoTemaAtual()) + 1) % MODOS_TEMA.length];
  aplicarTema(proximo);
});
aplicarTema(modoTemaAtual());

/* ---------- utilidades ---------- */
function escapar(texto) {
  return String(texto ?? "").replace(/[&<>"']/g, c =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
const semAcento = s => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const capaDe = l => l.capa_url_url || ("/edicoes/" + l.slug + "-capa.jpg");
const epubDe = l => l.epub_url || ("/edicoes/" + l.slug + "-modernizado.epub");
const pdfDe = l => l.pdf_url || ("/edicoes/" + l.slug + "-modernizado.pdf");
function tempoLeitura(l) {
  if (l.tempo_leitura_min) return l.tempo_leitura_min;
  return null;
}
function tempoTexto(min) {
  if (!min) return "";
  if (min < 60) return "~" + min + " min de leitura";
  const h = Math.floor(min / 60), m = min % 60;
  return "~" + h + "h" + (m ? String(m).padStart(2, "0") : "") + " de leitura";
}

/* ---------- estante ---------- */
const chaveEstante = "unlibrary-estante-v2";
const lerEstante = () => {
  try { return JSON.parse(localStorage.getItem(chaveEstante)) || []; } catch { return []; }
};
const salvarEstante = lista => localStorage.setItem(chaveEstante, JSON.stringify(lista));
const naEstante = slug => lerEstante().includes(slug);
function atualizarContador() { $("#contador-estante").textContent = lerEstante().length; }
function alternarEstante(slug) {
  const lista = lerEstante();
  const i = lista.indexOf(slug);
  if (i >= 0) lista.splice(i, 1); else lista.push(slug);
  salvarEstante(lista); atualizarContador();
  return i < 0;
}

/* ---------- catálogo: banco com reserva embutida ---------- */
async function carregarCatalogo() {
  try {
    const r = await fetch("/catalogo.json", { cache: "no-cache" });
    if (r.ok) CATALOGO = await r.json();
  } catch {}
  desenharTudo();
  try {
    const controle = new AbortController();
    const relogio = setTimeout(() => controle.abort(), 6000);
    const r = await fetch(SUPA_URL + "/rest/v1/livros?select=*&order=ordem.asc,titulo.asc", {
      headers: { apikey: SUPA_KEY, Authorization: "Bearer " + SUPA_KEY },
      signal: controle.signal,
    });
    clearTimeout(relogio);
    if (r.ok) {
      const dados = await r.json();
      if (Array.isArray(dados) && dados.length >= CATALOGO.length) {
        CATALOGO = dados;
        desenharTudo();
      }
    }
  } catch {}
}

/* ---------- grade de livros ---------- */
function livroHTML(l) {
  const guardado = naEstante(l.slug) ? '<span class="guardado">★ na estante</span>' : "";
  return '<a class="livro" href="#/livro/' + escapar(l.slug) + '" aria-label="Abrir ' + escapar(l.titulo) + '">' +
    '<span class="capa"><img src="' + escapar(capaDe(l)) + '" alt="Capa de ' + escapar(l.titulo) + '" loading="lazy"></span>' +
    '<span class="corpo"><h3>' + escapar(l.titulo) + "</h3>" +
    '<span class="autores">' + escapar(l.autor) + "</span>" +
    '<span class="rodape"><span class="ano-tag">' + (l.ano || "") + "</span>" + guardado + "</span>" +
    "</span></a>";
}
function gradeHTML(livros) {
  return '<div class="grade">' + livros.map(livroHTML).join("") + "</div>";
}
function mostrarLivros(livros, titulo, meta) {
  $("#titulo-secao").textContent = titulo;
  $("#meta-secao").textContent = meta;
  if (!livros.length) {
    $("#conteudo").innerHTML =
      '<div class="aviso"><p class="grande">Nada por aqui com esse nome.</p>' +
      "<p>A coleção cresce toda semana. Tente o sobrenome do autor ou um título mais curto.</p></div>";
    return;
  }
  $("#conteudo").innerHTML = gradeHTML(livros);
}
function prateleiraInicial() {
  const destaques = CATALOGO.filter(l => l.destaque);
  const lista = destaques.length ? destaques : CATALOGO.slice(0, 24);
  mostrarLivros(lista, "Prateleira de abertura",
    CATALOGO.length + " livros no acervo");
}
function distancia(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 99;
  const m = Array.from({length: a.length + 1}, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) m[0][j] = j;
  for (let i = 1; i <= a.length; i++)
    for (let j = 1; j <= b.length; j++)
      m[i][j] = Math.min(m[i-1][j] + 1, m[i][j-1] + 1,
        m[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
  return m[a.length][b.length];
}
function pontuarLivro(l, palavras) {
  const campos = [
    [semAcento(l.titulo), 10], [semAcento(l.autor), 9],
    [semAcento((l.genero || "") + " " + (l.subgenero || "")), 6],
    [semAcento((l.palavras_chave || []).join(" ")), 4],
    [semAcento(l.sinopse || ""), 2],
  ];
  let total = 0;
  for (const p of palavras) {
    let melhor = 0;
    for (const [texto, peso] of campos) {
      if (texto.includes(p)) { melhor = Math.max(melhor, peso); continue; }
      for (const token of texto.split(/[^a-z0-9]+/)) {
        if (!token) continue;
        if (token.startsWith(p) && p.length >= 3) melhor = Math.max(melhor, peso * 0.8);
        else if (p.length >= 4 && distancia(p, token) <= (p.length > 6 ? 2 : 1))
          melhor = Math.max(melhor, peso * 0.7);
      }
    }
    if (!melhor) return 0;
    total += melhor;
  }
  return total;
}
function buscar(termo) {
  const t = semAcento(termo).trim();
  if (!t) { prateleiraInicial(); return; }
  const palavras = t.split(/\s+/).filter(Boolean);
  const achados = CATALOGO
    .map(l => [pontuarLivro(l, palavras), l])
    .filter(([p]) => p > 0)
    .sort((a, b) => b[0] - a[0])
    .map(([, l]) => l);
  mostrarLivros(achados, "“" + termo + "”",
    achados.length + (achados.length === 1 ? " livro na coleção" : " livros na coleção"));
}
function mostrarEstante() {
  const slugs = lerEstante();
  const livros = slugs.map(s => CATALOGO.find(l => l.slug === s)).filter(Boolean);
  $("#meta-estante").textContent = livros.length
    ? livros.length + (livros.length === 1 ? " livro guardado" : " livros guardados")
    : "vazia por enquanto";
  if (!livros.length) {
    $("#conteudo-estante").innerHTML =
      '<div class="aviso"><p class="grande">Estante vazia, cheiro de madeira nova.</p>' +
      "<p>Busque um clássico no acervo, abra o livro e toque em “Guardar na estante”.</p>" +
      '<a class="botao" href="#/acervo">Ir para o acervo</a></div>';
    return;
  }
  $("#conteudo-estante").innerHTML = gradeHTML(livros);
}

/* ---------- página própria do livro ---------- */
function paragrafos(texto) {
  return String(texto || "").split(/\n\s*\n/).filter(Boolean)
    .map(p => "<p>" + escapar(p.trim()) + "</p>").join("");
}
function relacionados(l) {
  const mesmoAutor = CATALOGO.filter(x => x.slug !== l.slug && x.autor === l.autor);
  const mesmoGenero = CATALOGO.filter(x => x.slug !== l.slug && x.autor !== l.autor &&
    l.genero && x.genero === l.genero);
  return [...mesmoAutor, ...mesmoGenero].slice(0, 6);
}
function desenharLivro(slug) {
  const l = CATALOGO.find(x => x.slug === slug);
  const caixa = $("#conteudo-livro");
  if (!l) {
    caixa.innerHTML = '<div class="aviso"><p class="grande">Esse livro ainda não entrou na coleção.</p>' +
      '<p><a href="#/acervo">Voltar ao acervo</a></p></div>';
    return;
  }
  document.title = l.titulo + " · UnLibrary";
  const meta = [l.genero, l.subgenero, tempoTexto(tempoLeitura(l))].filter(Boolean).join(" · ");
  const guardado = naEstante(l.slug);
  const temas = (l.temas || []).map(t =>
    '<article class="tema"><h3>' + escapar(t.titulo) + "</h3><p>" + escapar(t.texto) + "</p></article>").join("");
  const personagens = (l.personagens || []).map(p =>
    '<article class="personagem"><h3>' + escapar(p.nome) + "</h3>" +
    (p.papel ? '<p class="papel">' + escapar(p.papel) + "</p>" : "") +
    "<p>" + escapar(p.texto) + "</p></article>").join("");
  const faq = (l.faq || []).map(f =>
    '<details class="faq"><summary>' + escapar(f.pergunta) + "</summary><p>" +
    escapar(f.resposta) + "</p></details>").join("");
  const rel = relacionados(l);
  const ficha = [
    ["Tipo", l.genero], ["Autor", l.autor], ["Publicação original", l.ano],
    ["Nível de leitura", l.nivel], ["Idade sugerida", l.idade],
    ["Indicado para", l.indicado], ["Tempo de leitura", tempoTexto(tempoLeitura(l))],
    ["Edição", "Português de hoje, ortografia atual"],
  ].filter(([, v]) => v).map(([k, v]) =>
    "<div><dt>" + escapar(k) + "</dt><dd>" + escapar(v) + "</dd></div>").join("");
  caixa.innerHTML =
    '<p class="migalha"><a href="#/acervo">Acervo</a> · ' + escapar(l.genero || "Livro") + "</p>" +
    '<div class="livro-topo">' +
      '<figure class="livro-capa"><img src="' + escapar(capaDe(l)) + '" alt="Capa de ' + escapar(l.titulo) + '"></figure>' +
      '<div class="livro-cabeca">' +
        '<p class="sobrelinha">' + escapar(l.autor) + (l.ano ? " · " + l.ano : "") + "</p>" +
        "<h1>" + escapar(l.titulo) + "</h1>" +
        (meta ? '<p class="livro-meta">' + escapar(meta) + "</p>" : "") +
        (l.citacao ? '<blockquote class="citacao">' + escapar(l.citacao) + "</blockquote>" : "") +
        '<div class="livro-acoes">' +
          '<a class="botao-principal" href="' + escapar(epubDe(l)) + '" download>Baixar EPUB</a>' +
          '<a class="botao-secundario" href="' + escapar(pdfDe(l)) + '" download>Baixar PDF</a>' +
          '<button class="botao-secundario" id="guardar" type="button">' +
            (guardado ? "★ Na sua estante" : "Guardar na estante") + "</button>" +
          '<button class="botao-secundario" id="enviar-kindle" type="button">Enviar pro meu Kindle</button>' +
        "</div>" +
        '<div class="envio-status" id="envio-status" role="status" aria-live="polite" hidden></div>' +
        '<p class="livro-nota">EPUB para Kindle e leitores digitais · PDF para ler ou imprimir</p>' +
        ((l.nivel || l.idade || l.indicado)
          ? '<p class="livro-indicacao">' +
            [l.nivel ? "Leitura <strong>" + escapar(l.nivel.toLowerCase()) + "</strong>" : "",
             l.idade ? "<strong>" + escapar(l.idade) + "</strong>" : "",
             l.indicado ? "indicado para <strong>" + escapar(l.indicado) + "</strong>" : ""]
              .filter(Boolean).join(" · ") + "</p>"
          : "") +
      "</div>" +
    "</div>" +
    (l.sinopse ? '<section class="livro-secao"><h2>Sobre a obra</h2>' + paragrafos(l.sinopse) + "</section>" : "") +
    (temas ? '<section class="livro-secao"><h2>O que está em jogo</h2><div class="temas">' + temas + "</div></section>" : "") +
    (personagens ? '<section class="livro-secao"><h2>Personagens</h2><div class="personagens">' + personagens + "</div></section>" : "") +
    (faq ? '<section class="livro-secao"><h2>Perguntas frequentes</h2>' + faq + "</section>" : "") +
    (rel.length ? '<section class="livro-secao"><h2>Leia também</h2>' + gradeHTML(rel) + "</section>" : "") +
    '<section class="livro-secao"><h2>Ficha</h2><dl class="ficha">' + ficha + "</dl></section>" +
    (l.autor_bio ? '<section class="livro-secao"><h2>Sobre o autor</h2>' + paragrafos(l.autor_bio) + "</section>" : "");
  $("#guardar").addEventListener("click", e => {
    const agora = alternarEstante(l.slug);
    e.target.textContent = agora ? "★ Na sua estante" : "Guardar na estante";
  });
  $("#enviar-kindle").addEventListener("click", async e => {
    const botao = e.target;
    if (!sessao) { location.hash = "#/conta"; return; }
    botao.disabled = true; botao.textContent = "Enviando…";
    try {
      const r = await fetch(SUPA_URL + "/rest/v1/perfis?select=*&id=eq." + sessao.user.id, {
        headers: { apikey: SUPA_KEY, Authorization: "Bearer " + sessao.access_token } });
      const perfil = r.ok ? (await r.json())[0] : null;
      if (!perfil || !perfil.kindle_email) {
        botao.disabled = false; botao.textContent = "Enviar pro meu Kindle";
        location.hash = "#/conta";
        return;
      }
      const envio = await fetch("/api/enviar-kindle", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: l.slug, titulo: l.titulo,
          kindleEmail: perfil.kindle_email, copiaEmail: !!perfil.copia_email,
          emailPessoal: sessao.user.email }),
      });
      const dados = await envio.json().catch(() => ({}));
      const status = $("#envio-status");
      const ICONES_ENVIO = {
      sucesso: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.5 9.5 17.5 19.5 6.5"/></svg>',
      erro: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 6v8"/><path d="M12 17.6v.4"/></svg>',
      info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="m4 7 8 6 8-6"/></svg>',
      };
      const mostrar = (titulo, texto, tipo) => {
      status.className = "envio-status " + (tipo || "info");
      status.innerHTML = '<span class="envio-icone" aria-hidden="true">' + ICONES_ENVIO[tipo || "info"] + "</span>" +
        '<div class="envio-corpo"><p class="envio-titulo">' + titulo + '</p>' +
        '<p class="envio-texto">' + texto + "</p></div>";
      status.hidden = false;
      };
      if (envio.ok && dados.direto) mostrar("A caminho do seu Kindle",
        "<strong>" + escapar(l.titulo) + "</strong> foi enviado e aparece na sua biblioteca em alguns minutos. " +
        "Se não chegar, confere se <strong>unlibrary@agentmail.to</strong> está na lista de remetentes aprovados da sua conta Amazon.", "sucesso");
      else mostrar("O envio não saiu desta vez",
        escapar(dados.erro || "O servidor de envio respondeu com erro (" + envio.status + ").") +
        " Baixa o arquivo aqui na página por enquanto.", "erro");
    } catch {
      const status = $("#envio-status");
      const ICONES_ENVIO = {
      sucesso: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.5 9.5 17.5 19.5 6.5"/></svg>',
      erro: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 6v8"/><path d="M12 17.6v.4"/></svg>',
      info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="m4 7 8 6 8-6"/></svg>',
      };
      const mostrar = (titulo, texto, tipo) => {
      status.className = "envio-status " + (tipo || "info");
      status.innerHTML = '<span class="envio-icone" aria-hidden="true">' + ICONES_ENVIO[tipo || "info"] + "</span>" +
        '<div class="envio-corpo"><p class="envio-titulo">' + titulo + '</p>' +
        '<p class="envio-texto">' + texto + "</p></div>";
      status.hidden = false;
      };
      mostrar("Não consegui falar com o servidor", "Confere sua conexão e tenta de novo. Se preferir, baixa o arquivo aqui na página.", "erro");
    } finally {
      botao.disabled = false; botao.textContent = "Enviar pro meu Kindle";
    }
  });
  window.scrollTo({ top: 0 });
}

/* ---------- rotas ---------- */
function aplicarRota() {
  const h = location.hash.replace(/^#\/?/, "");
  const partes = h.split("/");
  rotaAtual = partes[0] || "inicio";
  if (!["inicio", "acervo", "estante", "livro", "conta"].includes(rotaAtual)) rotaAtual = "inicio";
  document.querySelectorAll(".pagina").forEach(p =>
    p.classList.toggle("ativa", p.id === "pagina-" + rotaAtual));
  document.querySelectorAll("[data-rota]").forEach(a =>
    a.setAttribute("aria-current", a.dataset.rota === rotaAtual ? "page" : "false"));
  if (rotaAtual !== "livro") document.title = "UnLibrary";
  if (rotaAtual === "estante") mostrarEstante();
  if (rotaAtual === "livro") desenharLivro(decodeURIComponent(partes[1] || ""));
  if (rotaAtual === "conta") desenharConta();
}
window.addEventListener("hashchange", aplicarRota);

function irParaBusca(termo) {
  location.hash = "#/acervo";
  $("#campo").value = termo;
  buscar(termo);
}
$("#form-busca").addEventListener("submit", e => {
  e.preventDefault(); buscar($("#campo").value);
});
$("#campo").addEventListener("input", e => buscar(e.target.value));
$("#form-busca-hero").addEventListener("submit", e => {
  e.preventDefault(); irParaBusca($("#campo-hero").value);
});
document.querySelectorAll("[data-termo]").forEach(b =>
  b.addEventListener("click", () => irParaBusca(b.dataset.termo)));

function desenharAutores() {
  const autores = [...new Set(CATALOGO.map(l => l.autor))].slice(0, 18);
  const trilho = $("#trilho-autores");
  if (trilho && autores.length) {
    const seq = autores.map(a => "<span>" + escapar(a) + "</span>").join('<span class="ponto">·</span>');
    trilho.innerHTML = seq + '<span class="ponto">·</span>' + seq;
  }
  const contador = $("#contador-colecao");
  if (contador) contador.textContent = CATALOGO.length;
}
function desenharTudo() {
  desenharAutores();
  atualizarContador();
  if (rotaAtual === "acervo" && !$("#campo").value) prateleiraInicial();
  if (rotaAtual === "estante") mostrarEstante();
  if (rotaAtual === "livro") {
    const slug = decodeURIComponent(location.hash.replace(/^#\/?livro\//, ""));
    desenharLivro(slug);
  }
}

/* ---------- conta, perfil e Kindle ---------- */
const EMAIL_REMETENTE = "unlibrary@agentmail.to"; /* remetente aprovado na Amazon, envio direto ao Kindle */
let sessao = null;
try { sessao = JSON.parse(localStorage.getItem("unlibrary-sessao")); } catch {}
const guardarSessao = s => {
  sessao = s;
  try {
    if (s) localStorage.setItem("unlibrary-sessao", JSON.stringify(s));
    else localStorage.removeItem("unlibrary-sessao");
  } catch {}
  desenharContaNav();
};
async function authFetch(caminho, corpo, metodo) {
  const r = await fetch(SUPA_URL + caminho, {
    method: metodo || "POST",
    headers: { apikey: SUPA_KEY, "Content-Type": "application/json",
      ...(sessao ? { Authorization: "Bearer " + sessao.access_token } : {}) },
    body: corpo ? JSON.stringify(corpo) : undefined,
  });
  const dados = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(dados.msg || dados.message || dados.error_description || "algo tropeçou, tenta de novo");
  return dados;
}
async function sincronizarEstante() {
  if (!sessao) return;
  try {
    const r = await fetch(SUPA_URL + "/rest/v1/estante_usuario?select=slug", {
      headers: { apikey: SUPA_KEY, Authorization: "Bearer " + sessao.access_token } });
    if (!r.ok) return;
    const remota = (await r.json()).map(x => x.slug);
    const local = lerEstante();
    const uniao = [...new Set([...remota, ...local])];
    salvarEstante(uniao); atualizarContador();
    const faltam = uniao.filter(s => !remota.includes(s));
    if (faltam.length) {
      await fetch(SUPA_URL + "/rest/v1/estante_usuario", {
        method: "POST",
        headers: { apikey: SUPA_KEY, Authorization: "Bearer " + sessao.access_token,
          "Content-Type": "application/json", Prefer: "resolution=ignore-duplicates" },
        body: JSON.stringify(faltam.map(slug => ({ user_id: sessao.user.id, slug }))),
      });
    }
  } catch {}
}
const alternarEstanteOriginal = alternarEstante;
alternarEstante = function (slug) {
  const agora = alternarEstanteOriginal(slug);
  if (sessao) {
    const url = SUPA_URL + "/rest/v1/estante_usuario" +
      (agora ? "" : "?user_id=eq." + sessao.user.id + "&slug=eq." + encodeURIComponent(slug));
    fetch(url, {
      method: agora ? "POST" : "DELETE",
      headers: { apikey: SUPA_KEY, Authorization: "Bearer " + sessao.access_token,
        "Content-Type": "application/json", Prefer: "resolution=ignore-duplicates" },
      body: agora ? JSON.stringify({ user_id: sessao.user.id, slug }) : undefined,
    }).catch(() => {});
  }
  return agora;
};
function desenharContaNav() {
  const link = $("#link-conta");
  if (link) link.textContent = sessao ? "Minha conta" : "Entrar";
}
async function desenharConta() {
  const caixa = $("#conteudo-conta");
  if (!sessao) {
    caixa.innerHTML =
      '<div class="conta-grade">' +
      '<section class="conta-cartao"><h2>Criar conta</h2>' +
      '<form id="form-cadastro">' +
      '<label>Nome<input required name="nome" autocomplete="name" placeholder="Seu nome"></label>' +
      '<label>Email<input required type="email" name="email" autocomplete="email" placeholder="voce@email.com"></label>' +
      '<label>Senha<input required type="password" name="senha" autocomplete="new-password" minlength="6" placeholder="Pelo menos 6 caracteres"></label>' +
      '<button class="botao-principal" type="submit">Criar minha conta</button>' +
      '<p class="conta-erro" id="erro-cadastro" role="alert"></p></form></section>' +
      '<section class="conta-cartao"><h2>Já tenho conta</h2>' +
      '<form id="form-login">' +
      '<label>Email<input required type="email" name="email" autocomplete="email" placeholder="voce@email.com"></label>' +
      '<label>Senha<input required type="password" name="senha" autocomplete="current-password" placeholder="Sua senha"></label>' +
      '<button class="botao-principal" type="submit">Entrar</button>' +
      '<button class="botao-link" id="esqueci" type="button">Esqueci minha senha</button>' +
      '<p class="conta-erro" id="erro-login" role="alert"></p></form></section>' +
      "</div>" +
      '<p class="conta-nota">Com conta, sua estante acompanha você em qualquer aparelho e você pode ' +
      "receber os livros direto no seu Kindle.</p>";
    $("#form-cadastro").addEventListener("submit", async e => {
      e.preventDefault();
      const f = new FormData(e.target);
      try {
        const dados = await authFetch("/auth/v1/signup", {
          email: f.get("email"), password: f.get("senha"),
          data: { nome: f.get("nome") },
        });
        if (dados.access_token) {
          guardarSessao(dados);
          await salvarPerfil({ nome: f.get("nome") });
          await sincronizarEstante();
          desenharConta();
        } else {
          $("#erro-cadastro").textContent =
            "Conta criada. Confirme pelo email que chegou e depois entre aqui.";
        }
      } catch (err) { $("#erro-cadastro").textContent = traduzErroAuth(err.message); }
    });
    $("#form-login").addEventListener("submit", async e => {
      e.preventDefault();
      const f = new FormData(e.target);
      try {
        const dados = await authFetch("/auth/v1/token?grant_type=password", {
          email: f.get("email"), password: f.get("senha"),
        });
        guardarSessao(dados);
        await sincronizarEstante();
        desenharConta();
      } catch (err) { $("#erro-login").textContent = traduzErroAuth(err.message); }
    });
    $("#esqueci").addEventListener("click", async () => {
      const email = document.querySelector('#form-login [name="email"]').value;
      if (!email) { $("#erro-login").textContent = "Pra mandar o link de recuperação, escreve seu email no campo acima."; return; }
      try {
        await authFetch("/auth/v1/recover", { email });
        $("#erro-login").textContent = "Se esse email tiver conta, o link de recuperação já saiu pra ele.";
      } catch (err) { $("#erro-login").textContent = traduzErroAuth(err.message); }
    });
    return;
  }
  let perfil = {};
  try {
    const r = await fetch(SUPA_URL + "/rest/v1/perfis?select=*&id=eq." + sessao.user.id, {
      headers: { apikey: SUPA_KEY, Authorization: "Bearer " + sessao.access_token } });
    if (r.ok) perfil = (await r.json())[0] || {};
  } catch {}
  const nome = perfil.nome || (sessao.user.user_metadata || {}).nome || "";
  caixa.innerHTML =
    '<section class="conta-cartao conta-perfil">' +
    "<h2>Olá" + (nome ? ", " + escapar(nome.split(" ")[0]) : "") + ".</h2>" +
    '<p class="conta-nota">' + escapar(sessao.user.email) + " · " +
      lerEstante().length + " livro(s) na estante</p>" +
    '<form id="form-perfil">' +
    '<label>Nome<input name="nome" value="' + escapar(nome) + '" autocomplete="name"></label>' +
    '<label>Email do seu Kindle<input name="kindle" type="email" value="' +
      escapar(perfil.kindle_email || "") + '" placeholder="seunome@kindle.com"></label>' +
    '<label class="conta-check"><input type="checkbox" name="copia" ' +
      (perfil.copia_email ? "checked" : "") +
      "> Enviar cópia pro meu email pessoal</label>" +
    '<div class="tutorial-kindle"><h3>Como ligar seu Kindle</h3><ol>' +
    '<li>Abra <a href="https://www.amazon.com.br/hz/mycd/preferences/myx#/home/settings/payment" target="_blank" rel="noopener">as preferências da sua conta Amazon</a> e entre com a conta ligada ao seu Kindle.</li>' +
    "<li>Desça até <strong>“Lista de e-mails aprovados para o envio de documentos pessoais”</strong>, toque em <strong>“Adicionar um novo endereço de e-mail”</strong> e adicione o nosso endereço de envio" +
    (EMAIL_REMETENTE
      ? ': <strong id="remetente">' + escapar(EMAIL_REMETENTE) + '</strong> ' +
        '<button class="botao-link" id="copiar-remetente" type="button">copiar</button>'
      : " (ele aparece aqui assim que o envio for ligado)") +
    ".</li>" +
    "<li>Na mesma página, suba até <strong>“Endereço de e-mail do Kindle”</strong>, copie o email do seu Kindle e cole no campo aqui de cima. Depois toque em Salvar.</li>" +
    "<li>Pronto: em qualquer livro, toque em <strong>“Enviar pro meu Kindle”</strong> e ele chega na sua biblioteca do Kindle.</li>" +
    "</ol></div>" +
    '<button class="botao-principal" type="submit">Salvar</button>' +
    '<p class="conta-erro" id="erro-perfil" role="alert"></p></form>' +
    '<div class="conta-acoes"><a class="botao-secundario" href="#/estante">Minha estante</a>' +
    '<button class="botao-secundario" id="sair" type="button">Sair</button></div>' +
    "</section>";
  $("#form-perfil").addEventListener("submit", async e => {
    e.preventDefault();
    const f = new FormData(e.target);
    try {
      await salvarPerfil({ nome: f.get("nome"), kindle_email: f.get("kindle") || null, copia_email: !!f.get("copia") });
      $("#erro-perfil").textContent = "Tudo salvo por aqui. ✓";
    } catch (err) { $("#erro-perfil").textContent = traduzErroAuth(err.message); }
  });
  const copiar = $("#copiar-remetente");
  if (copiar) copiar.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(EMAIL_REMETENTE); copiar.textContent = "copiado ✓"; }
    catch { copiar.textContent = "não deu pra copiar, seleciona o endereço e copia"; }
  });
  $("#sair").addEventListener("click", async () => {
    try { await authFetch("/auth/v1/logout", null); } catch {}
    guardarSessao(null);
    desenharConta();
  });
}
async function salvarPerfil(campos) {
  const r = await fetch(SUPA_URL + "/rest/v1/perfis", {
    method: "POST",
    headers: { apikey: SUPA_KEY, Authorization: "Bearer " + sessao.access_token,
      "Content-Type": "application/json", Prefer: "resolution=merge-duplicates" },
    body: JSON.stringify({ id: sessao.user.id, ...campos, atualizado_em: new Date().toISOString() }),
  });
  if (!r.ok) throw new Error("não consegui salvar agora");
}
function traduzErroAuth(msg) {
  const m = String(msg || "").toLowerCase();
  if (m.includes("invalid login")) return "Hmm, esse email e essa senha não combinam. Confere os dois com calma e tenta de novo.";
  if (m.includes("already registered") || m.includes("already been registered"))
    return "Esse email já tem conta. Entra ali do lado.";
  if (m.includes("password")) return "Senha curta demais: pelo menos 6 caracteres.";
  if (m.includes("email")) return "Confere o email e tenta de novo.";
  return "Algo tropeçou aqui. Tenta de novo em instantes.";
}

aplicarRota();
carregarCatalogo();
desenharContaNav();
sincronizarEstante();


function paginaNovaSenha(tipo) {
  const salvo = JSON.parse(sessionStorage.getItem("unlibrary-token-email") || "null");
  const titulo = tipo === "recovery" ? "Criar uma senha nova" : "Conta confirmada";
  const texto = tipo === "recovery"
    ? "Escolha a senha nova da sua conta. Depois é só entrar."
    : "Sua conta está confirmada. Se quiser, defina sua senha aqui e já entre pra montar sua estante.";
  $("#app").innerHTML =
    '<section class="conta"><h1>' + titulo + "</h1>" +
    '<p class="conta-sub">' + texto + "</p>" +
    (salvo
      ? '<form id="form-nova-senha" class="conta-form">' +
        '<label>Nova senha<input name="senha" type="password" required minlength="6" autocomplete="new-password"></label>' +
        '<button class="botao-primario" type="submit">Salvar senha</button>' +
        '<p class="conta-erro" id="conta-erro" role="alert"></p></form>'
      : '<p class="conta-nota">Esse link já foi usado ou venceu. Peça um novo em ' +
        '<a href="#/conta">Minha conta</a>.</p>') +
    "</section>";
  window.scrollTo(0, 0);
  const form = $("#form-nova-senha");
  if (!form) return;
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const senha = new FormData(form).get("senha");
    const r = await fetch(SUPA_URL + "/auth/v1/user", {
      method: "PUT",
      headers: { apikey: SUPA_KEY, Authorization: "Bearer " + salvo.token,
        "Content-Type": "application/json" },
      body: JSON.stringify({ password: senha }),
    });
    if (r.ok) {
      sessionStorage.removeItem("unlibrary-token-email");
      location.hash = "#/conta";
    } else {
      $("#conta-erro").textContent = "Não consegui salvar. O link pode ter vencido; peça um novo.";
    }
  });
}


function definirMeta(titulo, descricao, imagem, tipo) {
  document.title = titulo;
  const por = (sel, attr, valor) => { const el = document.querySelector(sel); if (el) el.setAttribute(attr, valor); };
  por('meta[name="description"]', "content", descricao);
  por('meta[property="og:title"]', "content", titulo);
  por('meta[property="og:description"]', "content", descricao);
  por('meta[property="og:type"]', "content", tipo || "website");
  por('meta[property="og:url"]', "content", location.href);
  por('meta[name="twitter:title"]', "content", titulo);
  por('meta[name="twitter:description"]', "content", descricao);
  if (imagem) {
    por('meta[property="og:image"]', "content", imagem);
    por('meta[name="twitter:image"]', "content", imagem);
  }
}
