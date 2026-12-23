#!/usr/bin/env python3
"""Patch cirurgico das trilhas no index.html da head + sitemap.xml.
Uso: patch_spa.py <index.html> <sitemap.xml> <saida-dir>
Cada ancora precisa existir exatamente 1 vez; se uma frente paralela
mexeu no trecho, para com erro em vez de atropelar."""
import sys, os, json
sys.path.insert(0, '/tmp/unlib3/work')
from trilhas_dados import TRILHAS

idx_path, sitemap_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(idx_path).read()
orig_len = len(s)

def troca(ancora, novo, nome):
    global s
    n = s.count(ancora)
    assert n == 1, f'ancora {nome}: {n} ocorrencias'
    s = s.replace(ancora, novo, 1)
    print('ok', nome)

CSS = """
/* ---------- trilhas de leitura ---------- */
.trilhas-grade{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:36px}
.trilha-cartao{display:grid;gap:12px;padding:24px;border:1px solid var(--linha);border-radius:20px;
  background:var(--superficie);text-decoration:none;color:var(--texto);
  transition:border-color .2s ease,transform .2s ease}
.trilha-cartao:hover{border-color:color-mix(in srgb,var(--verde) 55%,transparent);transform:translateY(-2px)}
.trilha-cartao-topo{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;justify-content:space-between}
.trilha-cartao h3{font-family:"Fraunces",Georgia,serif;font-size:26px;line-height:1.12;margin:0;letter-spacing:-.02em}
.trilha-conta{padding:4px 11px;border-radius:999px;background:var(--verde-suave);color:var(--verde);
  font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:600;white-space:nowrap}
.trilha-cartao p{margin:0;color:var(--texto-suave);font-size:15px;line-height:1.6}
.trilha-capas{display:flex;padding-left:14px}
.trilha-capas img{width:56px;height:auto;aspect-ratio:2/3;object-fit:contain;display:block;border-radius:4px;
  border:1px solid var(--linha);box-shadow:var(--sombra-capa);margin-left:-14px;background:var(--capa-fundo)}
.trilha-capas img:nth-child(2){transform:rotate(2deg) translateY(3px)}
.trilha-capas img:nth-child(3){transform:rotate(-2deg)}
.trilha-segmentos{display:flex;gap:6px}
.trilha-segmentos i{flex:1;height:9px;border-radius:99px;background:var(--superficie-2);border:1px solid var(--linha)}
.trilha-segmentos i.lido{background:var(--destaque-fundo);border-color:var(--destaque-fundo)}
.trilha-segmentos i.lendo{background:linear-gradient(90deg,var(--destaque-fundo) 50%,var(--superficie-2) 50%)}
.trilha-progresso-txt{font-size:14px;font-weight:700;color:var(--verde)}
.trilha-criterio{margin:26px 0 0;padding:16px 20px;border-left:3px solid var(--verde);
  background:var(--verde-suave);border-radius:0 12px 12px 0;font-size:15.5px;line-height:1.65;max-width:74ch}
.trilha-criterio p{margin:0 0 8px}.trilha-criterio p:last-child{margin:0}
.trilha-resumo{margin:30px 0 6px;padding:20px 22px;border:1px solid var(--linha);
  border-radius:18px;background:var(--superficie);max-width:820px}
.trilha-resumo .linha{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:baseline;justify-content:space-between}
.trilha-resumo strong{font-family:"Fraunces",Georgia,serif;font-size:21px}
.trilha-resumo .conta{font-family:"IBM Plex Mono",monospace;font-size:13px;color:var(--texto-suave)}
.trilha-resumo .trilha-segmentos{margin:14px 0 10px}
.trilha-resumo p{margin:0;color:var(--texto-suave);font-size:15px;line-height:1.6}
.trilha-resumo p a{color:var(--verde);font-weight:700}
.trilha-passos{list-style:none;margin:18px 0 0;padding:0;max-width:920px}
.trilha-passo{display:grid;grid-template-columns:64px 118px minmax(0,1fr);gap:22px;
  padding:30px 0;border-bottom:1px solid var(--linha);align-items:start;
  animation:entra .3s ease-out both}
.trilha-passo:last-child{border-bottom:0}
.trilha-passo .num{font-family:"Fraunces",Georgia,serif;font-size:44px;font-weight:900;line-height:1;
  color:var(--verde);text-align:center;padding-top:6px}
.trilha-passo .num small{display:block;font-family:"IBM Plex Mono",monospace;font-size:10.5px;
  font-weight:500;letter-spacing:.14em;text-transform:uppercase;color:var(--texto-suave);margin-top:8px}
.trilha-passo .capa{display:block}
.trilha-passo .capa img{display:block;width:118px;height:auto;aspect-ratio:2/3;object-fit:contain;
  border-radius:5px 11px 11px 5px;background:var(--capa-fundo);border:1px solid var(--linha);
  box-shadow:var(--sombra-capa)}
.trilha-passo h2{font-size:clamp(24px,3.4vw,32px);line-height:1.12;margin:0 0 4px;font-weight:800}
.trilha-passo h2 a{color:var(--texto);text-decoration:none}
.trilha-passo h2 a:hover{color:var(--verde);text-decoration:underline;text-underline-offset:4px}
.trilha-passo .autor{margin:0 0 12px;color:var(--texto-suave);font-size:15.5px}
.trilha-passo .porque{margin:0 0 10px;font-size:16.5px;line-height:1.7;max-width:66ch}
.trilha-passo .repare{margin:0 0 16px;color:var(--texto-suave);font-size:15px;line-height:1.65;max-width:66ch}
.trilha-passo .repare strong{color:var(--verde)}
.trilha-estado-linha{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center}
.trilha-selo{display:inline-flex;align-items:center;gap:7px;padding:6px 13px;border-radius:999px;
  background:var(--verde-suave);color:var(--verde);font-weight:750;font-size:13.5px;line-height:1.2}
.trilha-marcar{display:flex;flex-wrap:wrap;gap:8px}
.trilha-marcar button{min-height:42px;padding:9px 16px;border-radius:999px;cursor:pointer;
  border:1.5px solid var(--linha-forte);background:transparent;color:var(--texto);
  font:inherit;font-weight:700;font-size:14px;transition:border-color .16s ease,color .16s ease,background .16s ease}
.trilha-marcar button:hover{border-color:var(--verde);color:var(--verde)}
.trilha-marcar button[aria-pressed="true"]{background:var(--destaque-fundo);
  border-color:var(--destaque-fundo);color:var(--destaque-texto)}
.trilha-abrir{font-weight:750;font-size:14.5px;color:var(--verde);text-decoration:none}
.trilha-abrir:hover{text-decoration:underline;text-underline-offset:4px}
.trilhas-esqueleto{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:36px}
.trilhas-esqueleto .bloco{height:230px;border-radius:20px;border:1px solid var(--linha);
  background:var(--superficie-2);position:relative;overflow:hidden}
.trilhas-esqueleto .bloco::after{content:"";position:absolute;inset:0;
  background:linear-gradient(100deg,transparent 30%,color-mix(in srgb,var(--verde-suave) 55%,transparent) 50%,transparent 70%);
  background-size:220% 100%;animation:brilho 1.4s ease-in-out infinite}
@media(max-width:820px){
  .trilhas-grade,.trilhas-esqueleto{grid-template-columns:1fr}
  .trilha-passo{grid-template-columns:44px 84px minmax(0,1fr);gap:14px;padding:24px 0}
  .trilha-passo .num{font-size:32px}
  .trilha-passo .capa img{width:84px}
}
@media(max-width:520px){
  .trilha-passo{grid-template-columns:40px minmax(0,1fr)}
  .trilha-passo .capa{grid-column:2}
  .trilha-passo .capa img{width:96px}
  .trilha-passo .corpo{grid-column:2}
}
@media(prefers-reduced-motion:reduce){
  .trilha-cartao,.trilha-marcar button{transition:none}
  .trilha-passo{animation:none}
}

"""

JS = r"""
/* ---------- trilhas de leitura ----------
   Caminhos com ordem e o porquê de cada passo, dados em /trilhas.json.
   O progresso lê o mesmo estado da estante (quero-ler/lendo/lido +
   progresso do leitor + selo do Kindle): marcar aqui guarda na estante,
   marcar na estante acende o passo aqui. Quem lê no Kindle sem
   percentual marcado não ganha um 0% inventado. */
let TRILHAS = null, promessaTrilhas = null;
function carregarTrilhas() {
  if (!promessaTrilhas)
    promessaTrilhas = fetch("/trilhas.json")
      .then(r => r.ok ? r.json() : null)
      .then(d => { TRILHAS = d && Array.isArray(d.trilhas) ? d.trilhas : null; return TRILHAS; })
      .catch(() => null);
  return promessaTrilhas;
}
function estadoPassoTrilha(slug) {
  const temRegistro = !!lerMapaLocal(chaveEstadoEstante)[slug] || progressoDe(slug).pct > 0;
  const naEst = naEstante(slug);
  return { naEstante: naEst, estado: (naEst || temRegistro) ? estadoDe(slug) : null,
    pct: pctDe(slug), kindle: noKindle(slug) };
}
function resumoTrilha(trilha) {
  let lidos = 0, lendo = 0, proximo = null;
  for (const passo of trilha.passos) {
    const info = estadoPassoTrilha(passo.slug);
    if (info.estado === "lido" && info.naEstante) lidos++;
    else {
      if (info.estado === "lendo") lendo++;
      if (!proximo) proximo = passo;
    }
  }
  return { lidos, lendo, proximo, total: trilha.passos.length };
}
function segmentosTrilha(trilha) {
  return '<span class="trilha-segmentos" aria-hidden="true">' + trilha.passos.map(passo => {
    const info = estadoPassoTrilha(passo.slug);
    const classe = info.estado === "lido" && info.naEstante ? "lido"
      : info.estado === "lendo" ? "lendo" : "";
    return '<i class="' + classe + '"></i>';
  }).join("") + "</span>";
}
function progressoTextoTrilha(trilha) {
  const r = resumoTrilha(trilha);
  if (r.lidos === r.total) return "Trilha completa · " + r.lidos + " de " + r.total + " lidos";
  if (r.lidos || r.lendo)
    return r.lidos + " de " + r.total + " lidos" +
      (r.lendo ? " · " + r.lendo + " em andamento" : "");
  return r.total + " passos · na ordem";
}
function cartaoTrilha(trilha) {
  const capas = trilha.passos.slice(0, 3).map(passo => {
    const l = livroPorSlug(passo.slug);
    return l ? capaImg(l, ' loading="lazy"') : "";
  }).join("");
  return '<a class="trilha-cartao" href="#/trilha/' + escapar(trilha.id) + '">' +
    '<span class="trilha-cartao-topo"><h3>' + escapar(trilha.titulo) + "</h3>" +
    '<span class="trilha-conta">' + trilha.passos.length + " livros</span></span>" +
    '<span class="trilha-capas" aria-hidden="true">' + capas + "</span>" +
    "<p>" + escapar(trilha.chamada) + "</p>" + segmentosTrilha(trilha) +
    '<span class="trilha-progresso-txt">' + progressoTextoTrilha(trilha) + "</span></a>";
}
async function desenharTrilhasLanding() {
  const caixa = $("#trilhas-landing");
  if (!caixa || !CATALOGO.length) return;
  const trilhas = await carregarTrilhas();
  if (!trilhas || !document.body.contains(caixa)) return;
  caixa.innerHTML = trilhas.slice(0, 4).map(cartaoTrilha).join("");
}
const ESQUELETO_TRILHAS = '<div class="trilhas-esqueleto" aria-hidden="true">' +
  '<div class="bloco"></div>'.repeat(4) + "</div>";
function seloPassoTrilha(slug) {
  const info = estadoPassoTrilha(slug);
  if (!info.estado) return "";
  let texto;
  if (info.estado === "lido") texto = "Lido ✓";
  else if (info.estado === "lendo")
    texto = info.pct > 0 && info.pct < 100 ? "Lendo · " + info.pct + "%"
      : info.kindle ? "No seu Kindle · lendo" : "Lendo";
  else texto = "Quero ler · na estante";
  return '<span class="trilha-selo">' + escapar(texto) + "</span>";
}
function passoTrilhaHTML(trilha, passo, indice) {
  const l = livroPorSlug(passo.slug);
  if (!l) return "";
  const info = estadoPassoTrilha(passo.slug);
  const botoes = [["quero-ler", "Quero ler"], ["lendo", "Estou lendo"], ["lido", "Já li"]]
    .map(([estado, rotulo]) =>
      '<button type="button" data-trilha-marcar="' + estado + '" data-slug="' +
      escapar(passo.slug) + '" aria-pressed="' +
      String(info.naEstante && info.estado === estado) + '">' + rotulo + "</button>").join("");
  const ano = l.ano ? (l.ano < 0 ? Math.abs(l.ano) + " a.C." : l.ano) : "";
  return '<li class="trilha-passo" style="animation-delay:' + (indice * 45) + 'ms">' +
    '<span class="num">' + (indice + 1) + "<small>passo</small></span>" +
    '<a class="capa" href="#/livro/' + escapar(l.slug) + '" aria-label="Abrir ' +
      escapar(l.titulo) + '">' + capaImg(l, ' loading="lazy"') + "</a>" +
    '<div class="corpo"><h2><a href="#/livro/' + escapar(l.slug) + '">' +
      escapar(l.titulo) + "</a></h2>" +
    '<p class="autor">' + linkAutor(l.autor) + (ano ? " · " + ano : "") +
      (l.genero ? " · " + escapar(rotuloFiltro(l.genero)) : "") + "</p>" +
    '<p class="porque">' + escapar(passo.porque) + "</p>" +
    '<p class="repare"><strong>O que reparar:</strong> ' + escapar(passo.repare) + "</p>" +
    '<div class="trilha-estado-linha">' + seloPassoTrilha(passo.slug) +
    '<span class="trilha-marcar" role="group" aria-label="Marcar ' + escapar(l.titulo) +
      ' na estante">' + botoes + "</span>" +
    '<a class="trilha-abrir" href="#/livro/' + escapar(l.slug) + '">Abrir o livro ›</a>' +
    "</div></div></li>";
}
async function desenharTrilhasRota(partes, manterRolagem) {
  const caixa = $("#conteudo-descoberta");
  if (!caixa) return;
  const rolagem = manterRolagem ? window.scrollY : 0;
  if (!TRILHAS) caixa.innerHTML = ESQUELETO_TRILHAS;
  const trilhas = await carregarTrilhas();
  if (rotaAtual !== "trilhas" && rotaAtual !== "trilha") return;
  document.querySelectorAll('[data-rota="trilhas"]').forEach(a =>
    a.setAttribute("aria-current", "page"));
  if (!trilhas) {
    caixa.innerHTML = '<div class="aviso"><p class="grande">Não consegui carregar as trilhas agora.</p>' +
      '<p>Confere a conexão e tenta de novo, ou <a href="#/acervo">volta pro acervo</a>.</p></div>';
    return;
  }
  if (partes[0] === "trilhas") {
    document.title = "Trilhas de leitura · UnLibrary";
    const totalLivros = trilhas.reduce((n, t) => n + t.passos.length, 0);
    caixa.innerHTML = cabecaDescoberta(
      "Trilhas de leitura · " + trilhas.length + " caminhos · " + totalLivros + " livros",
      "Um livro puxa <em>o próximo</em>.",
      "Coleção é prateleira; trilha é caminho. Cada trilha tem seis livros do acervo numa ordem " +
      "pensada, com o porquê de cada passo e o que reparar na leitura. O progresso acompanha a sua " +
      "estante: marcou como lido lá, o passo acende aqui.") +
      '<div class="trilhas-grade">' + trilhas.map(cartaoTrilha).join("") + "</div>" +
      '<p class="descoberta-rodape">Prefere montar o seu caminho? ' +
      '<a href="#/colecoes">Vê as coleções da casa</a> ou <a href="#/acervo">filtra o acervo</a> ' +
      "por gênero, autor e época.</p>";
  } else {
    const trilha = trilhas.find(t => t.id === decodeURIComponent(partes[1] || ""));
    if (!trilha) {
      caixa.innerHTML = '<div class="aviso"><p class="grande">Essa trilha não existe.</p>' +
        '<p><a href="#/trilhas">Vê as trilhas de leitura</a>.</p></div>';
      return;
    }
    document.title = trilha.titulo + " · Trilhas · UnLibrary";
    const r = resumoTrilha(trilha);
    const proximoLivro = r.proximo ? livroPorSlug(r.proximo.slug) : null;
    const textoProgresso = r.lidos === r.total
      ? "Trilha completa. Todos os " + r.total + " livros lidos — a estante guarda o registro."
      : (r.lidos || r.lendo)
        ? 'Seu próximo passo: <a href="#/livro/' + escapar(r.proximo.slug) + '">' +
          escapar(proximoLivro ? proximoLivro.titulo : r.proximo.slug) +
          '</a>. O progresso vem da sua <a href="#/estante">estante</a>: marcou lá, conta aqui.'
        : 'Você ainda não começou esta trilha. Guarde o primeiro livro na ' +
          '<a href="#/estante">estante</a> como “quero ler” e o progresso aparece aqui, passo a passo.';
    const outras = trilhas.filter(t => t.id !== trilha.id)
      .map(t => '<a href="#/trilha/' + escapar(t.id) + '">' + escapar(t.titulo) + "</a>").join(" · ");
    caixa.innerHTML = '<p class="migalha"><a href="#/trilhas">Trilhas de leitura</a> · ' +
        escapar(trilha.titulo) + "</p>" +
      cabecaDescoberta("Trilha de leitura · " + r.total + " passos",
        escapar(trilha.titulo) + ".", escapar(trilha.chamada)) +
      '<div class="trilha-criterio"><p><strong>Para quem:</strong> ' + escapar(trilha.para_quem) +
        "</p><p><strong>Por que nesta ordem:</strong> " + escapar(trilha.ordem) + "</p></div>" +
      '<div class="trilha-resumo"><div class="linha"><strong>Seu progresso</strong>' +
        '<span class="conta">' + r.lidos + " de " + r.total + " lidos" +
        (r.lendo ? " · " + r.lendo + " em andamento" : "") + "</span></div>" +
        segmentosTrilha(trilha) + "<p>" + textoProgresso + "</p></div>" +
      '<ol class="trilha-passos">' +
        trilha.passos.map((passo, i) => passoTrilhaHTML(trilha, passo, i)).join("") + "</ol>" +
      '<p class="descoberta-rodape">Depois desta, outra trilha: ' + outras + ".</p>";
  }
  if (manterRolagem) window.scrollTo({ top: rolagem });
}
document.addEventListener("click", evento => {
  const botao = evento.target.closest && evento.target.closest("[data-trilha-marcar]");
  if (!botao || (rotaAtual !== "trilha" && rotaAtual !== "trilhas")) return;
  const slug = botao.dataset.slug, estado = botao.dataset.trilhaMarcar;
  if (!slug || !ESTADOS_LEITURA.includes(estado)) return;
  const lista = lerEstante();
  if (!lista.includes(slug)) {
    lista.push(slug);
    salvarEstante(lista);
    atualizarContador();
    if (typeof sincronizarEstante === "function") sincronizarEstante();
  }
  definirEstado(slug, estado);
  const partes = location.hash.replace(/^#\/?/, "").split("/");
  desenharTrilhasRota(partes, true);
});

"""

# 1 CSS
troca('/* ---------- presenca de leitura + autor da semana ---------- */',
      CSS + '/* ---------- presenca de leitura + autor da semana ---------- */', 'css')
# 2 nav principal
troca('<a href="#/colecoes" data-rota="colecoes">Coleções</a>',
      '<a href="#/colecoes" data-rota="colecoes">Coleções</a>\n        <a href="#/trilhas" data-rota="trilhas">Trilhas</a>', 'nav')
# 3 landing: secao apos colecoes
troca('''      <div class="colecoes-grade" id="colecoes-landing"></div>
    </section>''',
      '''      <div class="colecoes-grade" id="colecoes-landing"></div>
    </section>

    <section class="secao" aria-label="Trilhas de leitura">
      <p class="sobrelinha">Trilhas de leitura</p>
      <h2>Um livro puxa <em>o próximo</em>.</h2>
      <p class="intro">Caminhos com ordem pensada e o porquê de cada passo: começar por Machado sem medo, atravessar a ficção científica clássica, seguir Sherlock do primeiro caso ao duelo final. O progresso acompanha a sua estante.</p>
      <div class="trilhas-grade" id="trilhas-landing" aria-busy="true"><div class="trilhas-esqueleto" aria-hidden="true" style="margin-top:0"><div class="bloco"></div><div class="bloco"></div></div></div>
      <p class="descoberta-rodape"><a href="#/trilhas">Ver as oito trilhas ›</a></p>
    </section>''', 'landing')
# 4 rodape Explorar
troca('<li><a href="#/colecoes">Coleções</a></li>',
      '<li><a href="#/colecoes">Coleções</a></li>\n        <li><a href="#/trilhas">Trilhas de leitura</a></li>', 'rodape')
# 5 rotas de descoberta
troca('const ROTAS_DESCOBERTA = ["colecoes", "colecao", "autor", "paises", "sobre"];',
      'const ROTAS_DESCOBERTA = ["colecoes", "colecao", "autor", "paises", "sobre", "trilhas", "trilha"];', 'rotas')
# 6 branch na descoberta (antes de baixar descobertas.json)
troca('  if (rota === "sobre") return desenharSobre(caixa);',
      '  if (rota === "sobre") return desenharSobre(caixa);\n  if (rota === "trilhas" || rota === "trilha") return desenharTrilhasRota(partes);', 'branch')
# 7 JS das trilhas antes de desenharSobre
troca('function desenharSobre(caixa) {', JS + 'function desenharSobre(caixa) {', 'js')
# 8 landing draw
troca('  desenharColecoesLanding();',
      '  desenharColecoesLanding();\n  desenharTrilhasLanding();', 'desenhar-tudo')
# 9 crosslink na pagina de colecoes
troca("'<p class=\"descoberta-rodape\">Quer outro recorte? <a href=\"#/paises\">Vê os livros por país</a> ou ' +",
      "'<p class=\"descoberta-rodape\">Quer um caminho com ordem, em vez de prateleira? <a href=\"#/trilhas\">Vê as trilhas de leitura</a>. Outro recorte: <a href=\"#/paises\">livros por país</a> ou ' +",
      'crosslink-colecoes')

assert 'clube' not in s.lower().split('trilhas de leitura')[1][:2000]
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w').write(s)
print('index.html', orig_len, '->', len(s))

# ---------- sitemap ----------
sm = open(sitemap_path).read()
novas = ['https://unlib.vercel.app/trilhas.html',
         'https://unlib.vercel.app/#/trilhas'] + \
        [f"https://unlib.vercel.app/trilha/{t['id']}.html" for t in TRILHAS] + \
        [f"https://unlib.vercel.app/#/trilha/{t['id']}" for t in TRILHAS]
faltando = [u for u in novas if f'<loc>{u}</loc>' not in sm]
assert '</urlset>' in sm
if faltando:
    bloco = ''.join(f'<url><loc>{u}</loc></url>\n' for u in faltando)
    sm = sm.replace('</urlset>', bloco + '</urlset>', 1)
open(os.path.join(out, 'sitemap.xml'), 'w').write(sm)
print('sitemap urls:', sm.count('<url>'), 'novas:', len(faltando))
