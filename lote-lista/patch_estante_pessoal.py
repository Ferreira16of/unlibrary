#!/usr/bin/env python3
"""Patch ancorado/idempotente da estante pessoal do UnLibrary.

Uso: patch.py <entrada.html> <saida.html>
Aplica sobre a head atual do repo; se o marcador ja existe, nao mexe.
"""
import sys

MARCA = "estante pessoal: estados, progresso e estatisticas"

CSS = """
/* ---------- estante pessoal: estados, progresso e estatisticas ---------- */
.retrato-estante{
  margin-top:38px;display:grid;grid-template-columns:1.02fr 1.18fr 1fr;
  gap:clamp(26px,4vw,52px);padding:clamp(26px,4vw,40px);border-radius:26px;
  background:linear-gradient(135deg,#0a2416,#123524 55%,#17452c);
  color:#f6f1e6;box-shadow:var(--sombra);
}
.retrato-rotulo{
  font-family:"IBM Plex Mono",monospace;font-size:11px;font-weight:500;
  letter-spacing:.16em;text-transform:uppercase;color:#a8cbb2;margin:0 0 16px;
}
.retrato-total{margin:0;font-family:"Fraunces",Georgia,serif;font-size:20px;line-height:1.2}
.retrato-total strong{display:block;font-size:64px;font-weight:900;line-height:.95;letter-spacing:-.02em}
.retrato-total span{color:#cfe3d2;font-style:italic}
.retrato-estados{list-style:none;display:flex;gap:26px;padding:0;margin:22px 0 0}
.retrato-estados li{font-size:12.5px;color:#b9d2bf;line-height:1.35}
.retrato-estados strong{display:block;font-family:"Fraunces",Georgia,serif;font-size:24px;font-weight:800;color:#fff;line-height:1.1}
.retrato-tempo-total{margin:0;font-family:"Fraunces",Georgia,serif;font-size:42px;font-weight:800;line-height:1.05}
.retrato-tempo-total span{font-family:"Archivo",system-ui,sans-serif;font-size:13.5px;font-weight:500;color:#b9d2bf}
.retrato-barra{height:8px;border-radius:99px;background:rgba(246,241,230,.18);margin:18px 0 11px;overflow:hidden}
.retrato-barra span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#7fc79a,#d9a441);transition:width .5s cubic-bezier(.22,1,.36,1)}
.retrato-tempo-detalhe{font-size:13.5px;color:#cfe3d2;margin:0;line-height:1.55}
.genero-linha{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:5px 12px;margin-bottom:13px;font-size:13.5px}
.genero-linha .nome{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.genero-linha .conta{font-family:"IBM Plex Mono",monospace;font-size:12px;color:#a8cbb2}
.genero-barra{grid-column:1/-1;height:5px;border-radius:99px;background:rgba(246,241,230,.16);overflow:hidden}
.genero-barra span{display:block;height:100%;border-radius:99px;background:#a8cbb2;transition:width .5s cubic-bezier(.22,1,.36,1)}
.autores-linha{margin:18px 0 0;padding-top:15px;border-top:1px solid rgba(246,241,230,.18);font-size:13.5px;color:#cfe3d2;line-height:1.75}
.autores-linha strong{color:#fff;font-weight:700}
.abas-estante{
  display:flex;gap:6px;margin:30px 0 4px;padding:5px;width:fit-content;max-width:100%;
  border:1px solid var(--linha);border-radius:999px;background:var(--superficie);
  overflow-x:auto;scrollbar-width:none;
}
.abas-estante::-webkit-scrollbar{display:none}
.aba-estante{
  border:0;background:transparent;border-radius:999px;padding:9px 17px;
  font-size:14px;font-weight:700;color:var(--texto-suave);white-space:nowrap;
  transition:background .18s ease,color .18s ease;
}
.aba-estante:hover{color:var(--verde)}
.aba-estante.ativa{background:var(--destaque-fundo);color:var(--destaque-texto)}
.aba-estante .conta{font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:500;opacity:.75;margin-left:7px}
.estante-aviso{margin:16px 2px 0;color:var(--verde);font-weight:650;font-size:14px}
.grupo-estante{margin-top:44px}
.grupo-estante-cabeca{display:flex;align-items:baseline;gap:13px;border-bottom:1px solid var(--linha);padding-bottom:12px}
.grupo-estante-cabeca h2{font-size:27px;margin:0;line-height:1.1}
.grupo-estante-cabeca .conta{font-family:"IBM Plex Mono",monospace;font-size:12.5px;color:var(--texto-suave)}
.grupo-estante .prateleira-grade{margin-top:30px}
.aba-vazia{margin-top:38px;padding:40px 32px;border:1.5px dashed var(--linha-forte);border-radius:22px;background:var(--superficie)}
.aba-vazia h2{font-size:clamp(26px,3.4vw,34px);line-height:1.1;margin:0 0 12px}
.aba-vazia p{color:var(--texto-suave);font-size:15.5px;line-height:1.65;margin:0 0 24px;max-width:52ch}
.estado-controle{
  display:grid;grid-template-columns:1.35fr .92fr .78fr;gap:3px;padding:3px;
  margin-top:15px;border:1px solid var(--linha);border-radius:999px;background:var(--superficie);
}
.estado-botao{
  border:0;background:transparent;border-radius:999px;padding:7px 2px;
  font-size:11.5px;font-weight:700;letter-spacing:-.01em;color:var(--texto-suave);white-space:nowrap;
  transition:background .18s ease,color .18s ease;
}
.estado-botao:hover{color:var(--verde)}
.estado-botao.ativo{background:var(--destaque-fundo);color:var(--destaque-texto)}
.progresso-leitura{display:block;margin-top:13px}
.progresso-rotulo{display:flex;justify-content:space-between;align-items:baseline;font-size:12px;font-weight:650;color:var(--texto-suave)}
.progresso-rotulo strong{font-family:"IBM Plex Mono",monospace;font-size:12.5px;font-weight:500;color:var(--verde)}
.progresso-slider{-webkit-appearance:none;appearance:none;width:100%;height:26px;margin:1px 0 0;background:transparent;cursor:pointer}
.progresso-slider::-webkit-slider-runnable-track{
  height:6px;border-radius:99px;
  background:linear-gradient(90deg,var(--verde) var(--pct,0%),var(--verde-suave) var(--pct,0%));
}
.progresso-slider::-webkit-slider-thumb{
  -webkit-appearance:none;appearance:none;width:20px;height:20px;margin-top:-7px;border-radius:50%;
  background:var(--superficie);border:2.5px solid var(--verde);
  box-shadow:0 4px 10px -4px rgba(12,45,27,.55);transition:transform .15s ease;
}
.progresso-slider:hover::-webkit-slider-thumb,.progresso-slider:active::-webkit-slider-thumb{transform:scale(1.12)}
.progresso-slider::-moz-range-track{height:6px;border-radius:99px;background:var(--verde-suave)}
.progresso-slider::-moz-range-progress{height:6px;border-radius:99px;background:var(--verde)}
.progresso-slider::-moz-range-thumb{
  width:15px;height:15px;border-radius:50%;background:var(--superficie);
  border:2.5px solid var(--verde);box-shadow:0 4px 10px -4px rgba(12,45,27,.55);
}
.progresso-cap{display:block;font-size:11.5px;color:var(--texto-suave);margin-top:1px}
.painel-leitura{
  margin:0 0 22px;padding:18px 20px 14px;max-width:520px;
  border:1px solid var(--linha);border-radius:18px;background:var(--superficie);
}
.painel-leitura-rotulo{
  font-family:"IBM Plex Mono",monospace;font-size:11px;font-weight:500;
  letter-spacing:.16em;text-transform:uppercase;color:var(--verde);margin:0;
}
.painel-leitura .estado-controle{margin-top:13px}
.painel-leitura .estado-botao{font-size:13px;padding:9px 4px}
@media(max-width:900px){
  .retrato-estante{grid-template-columns:1fr 1fr}
  .retrato-gostos{grid-column:1/-1}
}
@media(max-width:620px){
  .retrato-estante{grid-template-columns:1fr;gap:30px;padding:26px 22px;border-radius:22px}
  .retrato-total strong{font-size:52px}
  .retrato-tempo-total{font-size:34px}
  .abas-estante{width:100%}
  .aba-estante{flex:1;padding-inline:6px;font-size:13px}
  .aba-estante .conta{margin-left:4px}
  .aba-vazia{padding:30px 22px}
  .painel-leitura{padding:16px 16px 12px}
}

"""

ARMAZENAMENTO = """
/* ---------- estante pessoal: estado e progresso de leitura ---------- */
/* Cada livro guardado tem um estado: "quero-ler", "lendo" ou "lido".
   O progresso segue o formato combinado com o leitor embutido:
   localStorage "unlib-progresso" = { slug: { cap, total, pct, atualizado } }.
   Coerencia entre estado e percentual: lido e 100%; comecar a ler sai
   do 0 (marcar "lendo" com 0% vira 1%); voltar pra "quero ler" zera o
   percentual, sem apagar o capitulo que o leitor guardou. Se o leitor
   gravar um progresso mais novo que o estado, o estado acompanha o
   percentual (abriu e avancou no leitor, vira "lendo" sozinho). */
const ESTADOS_LEITURA = ["quero-ler", "lendo", "lido"];
const ROTULOS_ESTADO = { "quero-ler": "Quero ler", lendo: "Lendo", lido: "Lido" };
const chaveEstadoEstante = "unlib-estante-estado";
const chaveProgresso = "unlib-progresso";
const lerMapaLocal = chave => {
  try {
    const valor = JSON.parse(localStorage.getItem(chave));
    return valor && typeof valor === "object" && !Array.isArray(valor) ? valor : {};
  } catch { return {}; }
};
const salvarMapaLocal = (chave, mapa) => {
  try { localStorage.setItem(chave, JSON.stringify(mapa)); } catch {}
};
const instanteDe = valor => {
  if (typeof valor === "number" && isFinite(valor)) return valor;
  const tempo = Date.parse(valor || "");
  return isNaN(tempo) ? 0 : tempo;
};
const pctValido = valor => Math.max(0, Math.min(100, Math.round(Number(valor) || 0)));
function progressoDe(slug) {
  const p = lerMapaLocal(chaveProgresso)[slug] || {};
  return {
    cap: p.cap ?? null, total: p.total ?? null,
    pct: pctValido(p.pct), atualizado: instanteDe(p.atualizado),
  };
}
function estadoDe(slug) {
  const salvo = lerMapaLocal(chaveEstadoEstante)[slug] || {};
  const estadoSalvo = ESTADOS_LEITURA.includes(salvo.estado) ? salvo.estado : null;
  const progresso = progressoDe(slug);
  if (estadoSalvo && instanteDe(salvo.atualizado) >= progresso.atualizado) return estadoSalvo;
  if (progresso.pct >= 100) return "lido";
  if (progresso.pct > 0) return "lendo";
  return estadoSalvo || "quero-ler";
}
function pctDe(slug) {
  const estado = estadoDe(slug);
  if (estado === "lido") return 100;
  if (estado === "quero-ler") return 0;
  return Math.max(1, Math.min(99, progressoDe(slug).pct || 1));
}
function gravarLeitura(slug, estado, pct, quando) {
  const agora = quando || Date.now();
  const estados = lerMapaLocal(chaveEstadoEstante);
  estados[slug] = { estado, atualizado: agora };
  salvarMapaLocal(chaveEstadoEstante, estados);
  const progressos = lerMapaLocal(chaveProgresso);
  const anterior = progressos[slug] || {};
  progressos[slug] = {
    cap: anterior.cap ?? null, total: anterior.total ?? null,
    pct: pctValido(pct), atualizado: agora,
  };
  salvarMapaLocal(chaveProgresso, progressos);
}
function definirEstado(slug, estado) {
  if (!ESTADOS_LEITURA.includes(estado)) return;
  const pct = estado === "lido" ? 100
    : estado === "quero-ler" ? 0
    : Math.max(1, Math.min(99, progressoDe(slug).pct || 1));
  gravarLeitura(slug, estado, pct);
  enviarLeituraRemota(slug);
}
function definirProgresso(slug, pct) {
  const valor = pctValido(pct);
  gravarLeitura(slug, valor >= 100 ? "lido" : valor > 0 ? "lendo" : "quero-ler", valor);
  enviarLeituraRemota(slug);
}
"""

ESTANTE_NOVA = r'''const anoEstante = l => l.ano ? " · " + (l.ano < 0 ? Math.abs(l.ano) + " a.C." : l.ano) : "";
let abaEstante = "todos";
let mensagemEstante = "";
function controleLeituraHTML(l) {
  const estado = estadoDe(l.slug);
  const pct = pctDe(l.slug);
  const progresso = progressoDe(l.slug);
  const botoes = ESTADOS_LEITURA.map(valor =>
    '<button type="button" class="estado-botao' + (valor === estado ? " ativo" : "") +
    '" data-estado="' + valor + '" data-slug="' + escapar(l.slug) +
    '" aria-pressed="' + (valor === estado ? "true" : "false") + '">' +
    ROTULOS_ESTADO[valor] + "</button>").join("");
  const capitulo = progresso.cap && progresso.total
    ? '<span class="progresso-cap">capítulo ' + progresso.cap + " de " + progresso.total + "</span>"
    : "";
  return '<div class="estado-controle" role="group" aria-label="Estado de leitura de ' +
    escapar(l.titulo) + '">' + botoes + "</div>" +
    '<label class="progresso-leitura"><span class="progresso-rotulo"><span>Progresso</span>' +
    "<strong data-pct-rotulo>" + pct + "%</strong></span>" +
    '<input type="range" class="progresso-slider" min="0" max="100" step="1" value="' + pct +
    '" style="--pct:' + pct + '%" data-progresso="' + escapar(l.slug) +
    '" aria-label="Progresso de leitura de ' + escapar(l.titulo) + '">' + capitulo + "</label>";
}
function ligarControlesLeitura(raiz, aoMudar) {
  raiz.querySelectorAll("[data-estado]").forEach(botao =>
    botao.addEventListener("click", evento => {
      evento.stopPropagation();
      definirEstado(botao.dataset.slug, botao.dataset.estado);
      aoMudar(botao.dataset.slug, botao.dataset.estado);
    }));
  raiz.querySelectorAll("[data-progresso]").forEach(slider => {
    slider.addEventListener("click", evento => evento.stopPropagation());
    slider.addEventListener("input", () => {
      slider.style.setProperty("--pct", slider.value + "%");
      const rotulo = slider.closest(".progresso-leitura").querySelector("[data-pct-rotulo]");
      if (rotulo) rotulo.textContent = slider.value + "%";
    });
    slider.addEventListener("change", () => {
      definirProgresso(slider.dataset.progresso, Number(slider.value));
      aoMudar(slider.dataset.progresso, estadoDe(slider.dataset.progresso));
    });
  });
}
const selecaoLoteAtiva = () => {
  try { return !!(selecaoEstante && selecaoEstante.ativa); } catch { return false; }
};
function livroNaPrateleiraHTML(l) {
  const selecionando = selecaoLoteAtiva();
  const marcado = selecionando && selecaoEstante.slugs.has(l.slug);
  return '<article class="na-prateleira' + (selecionando ? " selecionavel" : "") +
    (marcado ? " selecionado" : "") + '" data-cartao="' + escapar(l.slug) + '">' +
    (selecionando
      ? '<label class="selecao-caixa"><input type="checkbox" data-selecionar="' + escapar(l.slug) + '"' +
        (marcado ? " checked" : "") + ' aria-label="Selecionar ' + escapar(l.titulo) + ' pra enviar ao Kindle">' +
        '<span class="selecao-marca" aria-hidden="true">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.5 9.5 17.5 19.5 6.5"/></svg>' +
        "</span></label>"
      : "") +
    '<a class="capa-link" href="#/livro/' + escapar(l.slug) + '" aria-label="Abrir ' + escapar(l.titulo) + '">' +
    '<span class="capa-caixa">' + capaImg(l, ' loading="lazy"') + "</span></a>" +
    '<span class="tabua" aria-hidden="true"></span>' +
    '<span class="legenda"><h3><a href="#/livro/' + escapar(l.slug) + '">' + escapar(l.titulo) + "</a></h3>" +
    '<span class="autor">' + escapar(l.autor) + anoEstante(l) + "</span>" +
    controleLeituraHTML(l) +
    '<span class="acoes-estante"><a class="abrir" href="#/livro/' + escapar(l.slug) + '">Abrir</a>' +
    '<button type="button" class="tirar" data-tirar="' + escapar(l.slug) + '">Tirar</button></span>' +
    "</span></article>";
}
function formatoTempoEstante(minutos) {
  const total = Math.round(minutos);
  if (total < 60) return total + " min";
  let horas = Math.floor(total / 60), resto = total % 60;
  if (resto === 60) { horas++; resto = 0; }
  if (horas < 48) return horas + "h" + (resto ? String(resto).padStart(2, "0") : "");
  const dias = Math.floor(horas / 24), restoHoras = horas % 24;
  return dias + (dias === 1 ? " dia" : " dias") + (restoHoras ? " e " + restoHoras + "h" : "");
}
function estatisticasEstanteHTML(livros, contagens) {
  const tempoTotal = livros.reduce((soma, l) => soma + (tempoLeitura(l) || 0), 0);
  const tempoLido = livros.reduce((soma, l) =>
    soma + (tempoLeitura(l) || 0) * pctDe(l.slug) / 100, 0);
  const pctTempo = tempoTotal ? Math.round(tempoLido / tempoTotal * 100) : 0;
  const contar = campo => {
    const mapa = new Map();
    livros.forEach(l => { if (l[campo]) mapa.set(l[campo], (mapa.get(l[campo]) || 0) + 1); });
    return [...mapa.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "pt-BR"));
  };
  const generos = contar("genero").slice(0, 4);
  const autores = contar("autor").slice(0, 3);
  const maiorGenero = generos.length ? generos[0][1] : 1;
  const blocoTempo = tempoTotal
    ? '<div class="retrato-tempo"><p class="retrato-rotulo">Tempo de leitura</p>' +
      '<p class="retrato-tempo-total">~' + formatoTempoEstante(tempoTotal) +
      " <span>somando tudo que você guardou</span></p>" +
      '<div class="retrato-barra" role="img" aria-label="' + pctTempo +
      '% do tempo de leitura da estante já lido"><span style="width:' + pctTempo + '%"></span></div>' +
      '<p class="retrato-tempo-detalhe">' +
      (tempoLido >= 1
        ? "Você já leu ~" + formatoTempoEstante(tempoLido) + " disso. "
        : "Você ainda não começou nenhum deles. ") +
      (tempoTotal - tempoLido >= 1
        ? "Faltam ~" + formatoTempoEstante(tempoTotal - tempoLido) + " pra fechar a estante."
        : "Estante fechada, tudo lido.") +
      "</p></div>"
    : "";
  const blocoGostos = generos.length
    ? '<div class="retrato-gostos"><p class="retrato-rotulo">O que mais aparece</p>' +
      generos.map(([nome, conta]) =>
        '<div class="genero-linha"><span class="nome">' + escapar(nome) + '</span>' +
        '<span class="conta">' + conta + (conta === 1 ? " livro" : " livros") + "</span>" +
        '<span class="genero-barra"><span style="width:' +
        Math.max(12, Math.round(conta / maiorGenero * 100)) + '%"></span></span></div>').join("") +
      (autores.length
        ? '<p class="autores-linha">' + autores.map(([nome, conta]) =>
            "<strong>" + escapar(nome) + "</strong> · " + conta +
            (conta === 1 ? " livro" : " livros")).join("<br>") + "</p>"
        : "") +
      "</div>"
    : "";
  return '<section class="retrato-estante" aria-label="Estatísticas da sua estante">' +
    '<div class="retrato-numero"><p class="retrato-rotulo">O retrato da sua estante</p>' +
    '<p class="retrato-total"><strong>' + livros.length + "</strong><span>" +
    (livros.length === 1 ? "livro guardado" : "livros guardados") + "</span></p>" +
    '<ul class="retrato-estados">' +
    "<li><strong>" + contagens.lido + "</strong>" + (contagens.lido === 1 ? "lido" : "lidos") + "</li>" +
    "<li><strong>" + contagens.lendo + "</strong>lendo</li>" +
    "<li><strong>" + contagens["quero-ler"] + "</strong>quero ler</li></ul></div>" +
    blocoTempo + blocoGostos + "</section>";
}
const TEXTOS_ABA_VAZIA = {
  "quero-ler": ["Nada esperando leitura.",
    "Quando você guardar um livro pra depois, ele fica aqui, na fila."],
  lendo: ["Nenhum livro em andamento.",
    "Começou um? Marca como “Lendo” no cartão dele e acompanha o progresso por aqui."],
  lido: ["Nenhum livro terminado ainda.",
    "Quando fechar a última página de um deles, marca como “Lido”: ele ganha lugar aqui."],
};
function mostrarEstante() {
  const slugs = lerEstante();
  const livros = slugs.map(s => CATALOGO.find(l => l.slug === s)).filter(Boolean);
  let comConta = false;
  try { comConta = !!JSON.parse(localStorage.getItem("unlibrary-sessao")); } catch {}
  $("#conta-estante").innerHTML = livros.length
    ? "<b>" + livros.length + "</b> " + (livros.length === 1 ? "livro guardado" : "livros guardados") +
      (comConta ? " · salvo na sua conta" : " · neste navegador")
    : (comConta ? "salva na sua conta" : "neste navegador");
  $("#lede-estante").textContent = livros.length
    ? "O que você quer ler, o que está lendo e o que já leu, tudo no mesmo lugar."
    : "Guarde um livro e ele fica aqui, pronto pra abrir e baixar de novo.";
  if (!livros.length) {
    mensagemEstante = "";
    const comeco = ["dom-casmurro", "os-maias", "as-fabulas-de-esopo"]
      .map(slug => CATALOGO.find(l => l.slug === slug)).filter(Boolean);
    $("#conteudo-estante").innerHTML =
      '<section class="estante-vazia">' +
      '<div class="palco"><div class="cena" aria-hidden="true"><span class="fantasma">M</span><span class="fantasma">E</span>' +
      '<span class="fantasma deitado">C</span><span class="fantasma">L</span></div>' +
      '<div class="tabua" aria-hidden="true"></div></div>' +
      '<div class="texto-vazia">' + "<h2>Nenhum livro <em>guardado</em> ainda.</h2>" +
      "<p>Abra um livro no acervo e toque em “Guardar na estante”. " +
      (comConta
        ? "Ele aparece aqui e continua salvo na sua conta, em qualquer aparelho."
        : "Ele aparece aqui neste navegador. Com conta, a estante fica salva e abre em outro aparelho.") +
      "</p>" +
      '<a class="botao-acervo" href="#/acervo">Ver o acervo</a></div></section>' +
      (comeco.length
        ? '<section class="para-comecar"><p class="rotulo">Pra começar a estante</p>' +
          '<div class="para-comecar-grade">' + comeco.map(l =>
            '<article class="sugestao">' + capaImg(l, ' loading="lazy"') +
            '<span class="info"><h3><a href="#/livro/' + escapar(l.slug) + '">' + escapar(l.titulo) + "</a></h3>" +
            '<span class="autor">' + escapar(l.autor) + anoEstante(l) + "</span>" +
            '<button type="button" class="guardar" data-guardar="' + escapar(l.slug) + '">Guardar</button></span></article>'
          ).join("") + "</div></section>"
        : "");
    document.querySelectorAll("[data-guardar]").forEach(b =>
      b.addEventListener("click", () => { alternarEstante(b.dataset.guardar); mostrarEstante(); }));
    return;
  }
  const contagens = { "quero-ler": 0, lendo: 0, lido: 0 };
  livros.forEach(l => contagens[estadoDe(l.slug)]++);
  if (!["todos", ...ESTADOS_LEITURA].includes(abaEstante)) abaEstante = "todos";
  const abas = [{ valor: "todos", rotulo: "Todos", conta: livros.length }]
    .concat(ESTADOS_LEITURA.map(valor =>
      ({ valor, rotulo: ROTULOS_ESTADO[valor], conta: contagens[valor] })));
  const grade = lista =>
    '<div class="prateleira-grade">' + lista.map(livroNaPrateleiraHTML).join("") + "</div>";
  let corpo;
  if (abaEstante === "todos") {
    corpo = ["lendo", "quero-ler", "lido"].map(estado => {
      const lista = livros.filter(l => estadoDe(l.slug) === estado);
      if (!lista.length) return "";
      return '<section class="grupo-estante"><div class="grupo-estante-cabeca"><h2>' +
        ROTULOS_ESTADO[estado] + '</h2><span class="conta">' + lista.length +
        (lista.length === 1 ? " livro" : " livros") + "</span></div>" + grade(lista) + "</section>";
    }).join("");
  } else {
    const lista = livros.filter(l => estadoDe(l.slug) === abaEstante);
    corpo = lista.length
      ? '<section class="grupo-estante">' + grade(lista) + "</section>"
      : '<section class="aba-vazia"><h2>' + TEXTOS_ABA_VAZIA[abaEstante][0] + "</h2><p>" +
        TEXTOS_ABA_VAZIA[abaEstante][1] + "</p>" +
        '<button type="button" class="botao-acervo" data-aba-todos>Ver a estante inteira</button></section>';
  }
  const ferramentas = livros.length >= 2 && typeof ligarSelecaoEstante === "function"
    ? (selecaoLoteAtiva()
      ? '<div class="barra-selecao" role="region" aria-label="Enviar selecionados pro Kindle">' +
        '<p class="barra-conta" id="barra-conta" role="status"></p>' +
        '<button type="button" class="botao-barra enviar" id="enviar-selecionados">Enviar pro Kindle</button>' +
        '<button type="button" class="botao-barra" id="selecionar-todos">Selecionar todos</button>' +
        '<button type="button" class="botao-barra" id="cancelar-selecao">Cancelar</button>' +
        '<p class="barra-aviso" id="barra-aviso" hidden></p></div>'
      : '<div class="estante-ferramentas">' +
        '<p class="ferramentas-texto"><strong>Vai encher o Kindle?</strong> ' +
        "Seleciona vários livros da estante e manda tudo de uma vez, um arquivo por livro.</p>" +
        '<button type="button" class="botao-selecionar" id="modo-selecionar">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v11"/><path d="m7 10 5 5 5-5"/><path d="M4 19h16"/></svg>' +
        "Selecionar pra enviar</button></div>")
    : "";
  $("#conteudo-estante").innerHTML =
    estatisticasEstanteHTML(livros, contagens) +
    '<nav class="abas-estante" aria-label="Filtrar a estante por estado">' +
    abas.map(aba =>
      '<button type="button" class="aba-estante' + (aba.valor === abaEstante ? " ativa" : "") +
      '" data-aba-estante="' + aba.valor + '" aria-pressed="' +
      (aba.valor === abaEstante ? "true" : "false") + '">' + aba.rotulo +
      '<span class="conta">' + aba.conta + "</span></button>").join("") + "</nav>" +
    (mensagemEstante ? '<p class="estante-aviso" role="status">' + escapar(mensagemEstante) + "</p>" : "") +
    ferramentas +
    '<div id="resultado-envios" aria-live="polite"></div>' +
    corpo;
  $("#conteudo-estante").classList.toggle("selecionando", selecaoLoteAtiva());
  document.querySelectorAll("[data-aba-estante]").forEach(b =>
    b.addEventListener("click", () => { abaEstante = b.dataset.abaEstante; mensagemEstante = ""; mostrarEstante(); }));
  document.querySelectorAll("[data-aba-todos]").forEach(b =>
    b.addEventListener("click", () => { abaEstante = "todos"; mostrarEstante(); }));
  document.querySelectorAll("[data-tirar]").forEach(b =>
    b.addEventListener("click", () => { alternarEstante(b.dataset.tirar); mensagemEstante = ""; mostrarEstante(); }));
  ligarControlesLeitura($("#conteudo-estante"), (slug, estado) => {
    const livro = CATALOGO.find(l => l.slug === slug);
    const titulo = livro ? "“" + livro.titulo + "”" : "Livro";
    mensagemEstante = estado === "lido" ? titulo + " marcado como lido. Boa!"
      : estado === "lendo" ? titulo + " em andamento: " + pctDe(slug) + "% lido."
      : titulo + " voltou pra fila do “quero ler”.";
    mostrarEstante();
  });
  if (typeof ligarSelecaoEstante === "function") ligarSelecaoEstante(livros);
  if (typeof desenharResultadoEnvios === "function") desenharResultadoEnvios();
}
function painelLeituraLivroHTML(l) {
  return '<section class="painel-leitura" aria-label="Sua leitura deste livro">' +
    '<p class="painel-leitura-rotulo">Sua leitura</p>' + controleLeituraHTML(l) + "</section>";
}
function ligarPainelLeituraLivro(l) {
  const caixa = $("#painel-leitura-livro");
  if (!caixa || !caixa.firstChild) return;
  ligarControlesLeitura(caixa, () => {
    caixa.innerHTML = painelLeituraLivroHTML(l);
    ligarPainelLeituraLivro(l);
  });
}

'''

SINCRONIZACAO_NOVA = r'''/* Sincronizacao da estante entre aparelhos.
   Regra de merge, sem apagar dado de nenhum lado: a estante e a uniao
   dos livros guardados aqui e na conta; em conflito de estado ou
   progresso, vence o registro atualizado mais recentemente (estante
   local, linha da conta ou progresso do leitor); empatando o instante,
   vence o maior progresso. O resultado e gravado dos dois lados. */
async function sincronizarEstante() {
  if (!sessao) return;
  try {
    const [rEstante, rProgresso] = await Promise.all([
      fetchAutenticado(SUPA_URL + "/rest/v1/estante_usuario?select=slug,estado,progresso,atualizado_em"),
      fetchAutenticado(SUPA_URL + "/rest/v1/progresso_leitura?select=slug,capitulo,total_capitulos,pct,atualizado_em"),
    ]);
    if (!rEstante.ok) {
      /* Banco sem as colunas novas: mantem o comportamento antigo,
         so a uniao dos guardados, sem perder nada. */
      const rAntiga = await fetchAutenticado(SUPA_URL + "/rest/v1/estante_usuario?select=slug");
      if (!rAntiga.ok) return;
      const remota = (await rAntiga.json()).map(x => x.slug);
      const uniao = [...new Set([...remota, ...lerEstante()])];
      salvarEstante(uniao); atualizarContador();
      const faltam = uniao.filter(s => !remota.includes(s));
      if (faltam.length) {
        await fetchAutenticado(SUPA_URL + "/rest/v1/estante_usuario", {
          method: "POST",
          headers: { "Content-Type": "application/json", Prefer: "resolution=ignore-duplicates" },
          body: JSON.stringify(faltam.map(slug => ({ user_id: sessao.user.id, slug }))),
        });
      }
      return;
    }
    const remota = await rEstante.json();
    const progressoRemoto = rProgresso.ok ? await rProgresso.json() : [];
    const uniao = [...new Set([...remota.map(x => x.slug), ...lerEstante()])];
    const estados = lerMapaLocal(chaveEstadoEstante);
    const progressos = lerMapaLocal(chaveProgresso);
    const remotaPorSlug = new Map(remota.map(x => [x.slug, x]));
    const progressoRemotoPorSlug = new Map(
      (Array.isArray(progressoRemoto) ? progressoRemoto : []).map(x => [x.slug, x]));
    const linhasEstante = [];
    const linhasProgresso = [];
    const coerente = (estado, pct) => estado === "lido" ? 100
      : estado === "quero-ler" ? 0
      : Math.max(1, Math.min(99, pctValido(pct) || 1));
    for (const slug of uniao) {
      const eLocal = estados[slug] || {};
      const pLocal = progressos[slug] || {};
      const linha = remotaPorSlug.get(slug);
      const pr = progressoRemotoPorSlug.get(slug);
      const candidatos = [{
        estado: estadoDe(slug), pct: pctDe(slug),
        instante: Math.max(instanteDe(eLocal.atualizado), instanteDe(pLocal.atualizado)),
      }];
      if (linha) candidatos.push({
        estado: ESTADOS_LEITURA.includes(linha.estado) ? linha.estado : "quero-ler",
        pct: pctValido(linha.progresso), instante: instanteDe(linha.atualizado_em),
      });
      if (pr) candidatos.push({
        estado: pctValido(pr.pct) >= 100 ? "lido" : pctValido(pr.pct) > 0 ? "lendo" : "quero-ler",
        pct: pctValido(pr.pct), instante: instanteDe(pr.atualizado_em),
      });
      candidatos.sort((a, b) => b.instante - a.instante || b.pct - a.pct);
      const vencedor = candidatos[0];
      const estadoFinal = vencedor.estado;
      const pctFinal = coerente(estadoFinal, vencedor.pct);
      const instanteFinal = Math.max(...candidatos.map(c => c.instante)) || Date.now();
      /* Capitulo: fica o do registro de progresso mais novo que tiver um. */
      const capLocal = pLocal.cap ?? null, totalLocal = pLocal.total ?? null;
      const usarRemoto = pr && pr.capitulo != null &&
        instanteDe(pr.atualizado_em) >= instanteDe(pLocal.atualizado);
      const cap = usarRemoto ? pr.capitulo : capLocal;
      const total = usarRemoto ? (pr.total_capitulos ?? totalLocal) : totalLocal;
      estados[slug] = { estado: estadoFinal, atualizado: instanteFinal };
      progressos[slug] = { cap, total, pct: pctFinal, atualizado: instanteFinal };
      if (!linha || linha.estado !== estadoFinal || pctValido(linha.progresso) !== pctFinal) {
        linhasEstante.push({ user_id: sessao.user.id, slug, estado: estadoFinal,
          progresso: pctFinal, atualizado_em: new Date(instanteFinal).toISOString() });
      }
      if (!pr || pctValido(pr.pct) !== pctFinal ||
          (cap != null && pr.capitulo !== cap) || (total != null && pr.total_capitulos !== total)) {
        const linhaProgresso = { user_id: sessao.user.id, slug, pct: pctFinal,
          atualizado_em: new Date(instanteFinal).toISOString() };
        if (cap != null) linhaProgresso.capitulo = cap;
        if (total != null) linhaProgresso.total_capitulos = total;
        linhasProgresso.push(linhaProgresso);
      }
    }
    /* Progresso de livro lido sem guardar na estante tambem e uniao:
       o leitor grava capitulo aqui, e nada some de nenhum lado. */
    const foraDaEstante = new Set([
      ...Object.keys(progressos).filter(s => !uniao.includes(s)),
      ...progressoRemotoPorSlug.keys(),
    ]);
    for (const slug of foraDaEstante) {
      if (uniao.includes(slug)) continue;
      const pLocal = progressos[slug] || {};
      const pr = progressoRemotoPorSlug.get(slug);
      const instanteLocal = instanteDe(pLocal.atualizado);
      const instanteRemoto = pr ? instanteDe(pr.atualizado_em) : 0;
      const localVence = instanteLocal > instanteRemoto ||
        (instanteLocal === instanteRemoto && pctValido(pLocal.pct) >= pctValido(pr && pr.pct));
      if (localVence) {
        if (pLocal.pct != null || pLocal.cap != null) {
          const linhaProgresso = { user_id: sessao.user.id, slug,
            pct: pctValido(pLocal.pct),
            atualizado_em: new Date(instanteLocal || Date.now()).toISOString() };
          if (pLocal.cap != null) linhaProgresso.capitulo = pLocal.cap;
          if (pLocal.total != null) linhaProgresso.total_capitulos = pLocal.total;
          linhasProgresso.push(linhaProgresso);
        }
      } else if (pr) {
        progressos[slug] = {
          cap: pr.capitulo ?? (pLocal.cap ?? null),
          total: pr.total_capitulos ?? (pLocal.total ?? null),
          pct: pctValido(pr.pct), atualizado: instanteRemoto,
        };
      }
    }
    salvarMapaLocal(chaveEstadoEstante, estados);
    salvarMapaLocal(chaveProgresso, progressos);
    salvarEstante(uniao); atualizarContador();
    const cabecalhos = { "Content-Type": "application/json",
      Prefer: "resolution=merge-duplicates,return=minimal" };
    if (linhasEstante.length) {
      await fetchAutenticado(SUPA_URL + "/rest/v1/estante_usuario", {
        method: "POST", headers: cabecalhos, body: JSON.stringify(linhasEstante) });
    }
    if (linhasProgresso.length) {
      await fetchAutenticado(SUPA_URL + "/rest/v1/progresso_leitura", {
        method: "POST", headers: cabecalhos, body: JSON.stringify(linhasProgresso) });
    }
    if (rotaAtual === "estante") mostrarEstante();
  } catch {}
}
/* Estado/progresso mudou aqui: sobe pra conta na hora, se tiver conta.
   Capitulo so vai no corpo quando existe, pra nunca apagar o capitulo
   que outro aparelho (ou o leitor) gravou. */
function enviarLeituraRemota(slug) {
  try {
    if (!sessao || !naEstante(slug)) return;
    const progresso = progressoDe(slug);
    const quando = new Date(Math.max(Date.now(), progresso.atualizado || 0)).toISOString();
    const cabecalhos = { "Content-Type": "application/json",
      Prefer: "resolution=merge-duplicates,return=minimal" };
    fetchAutenticado(SUPA_URL + "/rest/v1/estante_usuario", {
      method: "POST", headers: cabecalhos,
      body: JSON.stringify({ user_id: sessao.user.id, slug,
        estado: estadoDe(slug), progresso: pctDe(slug), atualizado_em: quando }),
    }).catch(() => {});
    const linhaProgresso = { user_id: sessao.user.id, slug,
      pct: pctDe(slug), atualizado_em: quando };
    if (progresso.cap != null) linhaProgresso.capitulo = progresso.cap;
    if (progresso.total != null) linhaProgresso.total_capitulos = progresso.total;
    fetchAutenticado(SUPA_URL + "/rest/v1/progresso_leitura", {
      method: "POST", headers: cabecalhos, body: JSON.stringify(linhaProgresso),
    }).catch(() => {});
  } catch {}
}
const alternarEstanteOriginal = alternarEstante;
alternarEstante = function (slug) {
  const agora = alternarEstanteOriginal(slug);
  if (sessao) {
    const url = SUPA_URL + "/rest/v1/estante_usuario" +
      (agora ? "" : "?user_id=eq." + sessao.user.id + "&slug=eq." + encodeURIComponent(slug));
    fetchAutenticado(url, {
      method: agora ? "POST" : "DELETE",
      headers: { "Content-Type": "application/json", Prefer: "resolution=merge-duplicates" },
      body: agora ? JSON.stringify({ user_id: sessao.user.id, slug,
        estado: estadoDe(slug), progresso: pctDe(slug),
        atualizado_em: new Date().toISOString() }) : undefined,
    }).catch(() => {});
  }
  return agora;
};
'''


def trocar(texto, antigo, novo, rotulo):
    if antigo not in texto:
        raise SystemExit(f"ancora nao encontrada: {rotulo}")
    if texto.count(antigo) != 1:
        raise SystemExit(f"ancora ambigua ({texto.count(antigo)}x): {rotulo}")
    return texto.replace(antigo, novo)


def main():
    entrada, saida = sys.argv[1], sys.argv[2]
    html = open(entrada, encoding="utf-8").read()
    if MARCA in html:
        print("patch ja aplicado, nada a fazer")
        open(saida, "w", encoding="utf-8").write(html)
        return

    # 1. CSS, logo antes da secao da pagina do livro
    html = trocar(html, "/* ---------- página do livro ---------- */",
                  CSS + "/* ---------- página do livro ---------- */", "css")

    # 2. armazenamento de estado/progresso, depois do alternarEstante basico
    ancora = """function alternarEstante(slug) {
  const lista = lerEstante();
  const i = lista.indexOf(slug);
  if (i >= 0) lista.splice(i, 1); else lista.push(slug);
  salvarEstante(lista); atualizarContador();
  return i < 0;
}
"""
    html = trocar(html, ancora, ancora + ARMAZENAMENTO, "armazenamento")

    # 3. estante inteira: cartao com controle, estatisticas, abas, grupos
    inicio = html.index("const anoEstante")
    fim = html.index("/* ---------- página própria do livro ---------- */")
    html = html[:inicio] + ESTANTE_NOVA + html[fim:]

    # 4. painel "Sua leitura" na pagina do livro, sob o botao de guardar
    ancora_guardar = """          "<span>" + (guardado ? "Na sua estante" : "Guardar na estante") + "</span></button>" +"""
    html = trocar(html, ancora_guardar, ancora_guardar + """
        '<div id="painel-leitura-livro">' + (guardado ? painelLeituraLivroHTML(l) : "") + "</div>" +""",
                  "painel no livro")

    ancora_handler = """    botaoGuardar.querySelector("span").textContent = agora ? "Na sua estante" : "Guardar na estante";
  });"""
    html = trocar(html, ancora_handler, """    botaoGuardar.querySelector("span").textContent = agora ? "Na sua estante" : "Guardar na estante";
    const caixaPainel = $("#painel-leitura-livro");
    if (caixaPainel) {
      caixaPainel.innerHTML = agora ? painelLeituraLivroHTML(l) : "";
      ligarPainelLeituraLivro(l);
    }
  });
  ligarPainelLeituraLivro(l);""", "handler guardar")

    # 5. sincronizacao completa (estado + progresso) e envio imediato
    inicio = html.index("async function sincronizarEstante() {")
    fim = html.index("function desenharContaNav() {")
    html = html[:inicio] + SINCRONIZACAO_NOVA + html[fim:]

    open(saida, "w", encoding="utf-8").write(html)
    print(f"ok: {len(html)} bytes")


if __name__ == "__main__":
    main()
