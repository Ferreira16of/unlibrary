#!/usr/bin/env python3
"""Frente 3 UnLibrary: trilhas de leitura.
Gera site/trilhas.json, site/trilhas.html, site/trilha/<id>.html e aplica
patch cirurgico em site/index.html + site/sitemap.xml a partir dos arquivos
da head baixados em /tmp/unlib3/. Reaplicavel: cada ancora precisa existir
exatamente uma vez, senao para com erro (frentes paralelas)."""
import json, sys, os, html, re
sys.path.insert(0, '/tmp/unlib3/work')
from trilhas_dados import TRILHAS

BASE = '/tmp/unlib3'
OUT = os.path.join(BASE, 'work', 'site')
os.makedirs(os.path.join(OUT, 'trilha'), exist_ok=True)
CAT = {x['slug']: x for x in json.load(open('/home/hatch/workspace/projects/biblioteca-mcp/site/catalogo-leve.json'))}
assert len(CAT) == 400
for t in TRILHAS:
    for slug, porque, repare in t['passos']:
        assert slug in CAT, slug
        assert len(porque) > 80 and len(repare) > 40, slug

esc = lambda s: html.escape(str(s), quote=True)
ano_txt = lambda a: ('%d a.C.' % abs(a)) if isinstance(a, int) and a < 0 else str(a)

# ---------- trilhas.json (dados do SPA) ----------
dados = {"trilhas": [
    {"id": t["id"], "titulo": t["titulo"], "chamada": t["chamada"],
     "para_quem": t["para_quem"], "ordem": t["ordem"],
     "passos": [{"slug": s, "porque": p, "repare": r} for s, p, r in t["passos"]]}
    for t in TRILHAS]}
with open(os.path.join(OUT, 'trilhas.json'), 'w') as f:
    json.dump(dados, f, ensure_ascii=False, indent=1)

# ---------- paginas estaticas ----------
VERIF = 'D_zBtfDTcrhJIURleDHkSQRISozygxSeMiE0jfKStW8'
ADS = 'ca-pub-8923037253221093'

CSS = """
:root{--fundo:#f6f1e6;--superficie:#fffdf7;--superficie2:#f0e8d7;--texto:#17211a;
--suave:#4c584e;--linha:rgba(23,33,26,.16);--linha-forte:rgba(23,33,26,.34);
--verde:#14532d;--verde2:#1f6a3d;--verde-fundo:#14532d;--verde-texto:#fffdf7;
--profundo:#0c2d1b;--suave-verde:#dcead9;--capa-fundo:#e9dfc9;color-scheme:light}
@media(prefers-color-scheme:dark){:root:not([data-tema="claro"]){
--fundo:#0d140f;--superficie:#162019;--superficie2:#1d2a20;--texto:#f1ebdb;
--suave:#b7c2b2;--linha:rgba(241,235,219,.16);--linha-forte:rgba(241,235,219,.36);
--verde:#8fd3a8;--verde2:#a8dcb8;--verde-fundo:#256b41;--verde-texto:#ffffff;
--profundo:#0a2416;--suave-verde:#1d3325;--capa-fundo:#22301f;color-scheme:dark}}
:root[data-tema="escuro"]{--fundo:#0d140f;--superficie:#162019;--superficie2:#1d2a20;
--texto:#f1ebdb;--suave:#b7c2b2;--linha:rgba(241,235,219,.16);--linha-forte:rgba(241,235,219,.36);
--verde:#8fd3a8;--verde2:#a8dcb8;--verde-fundo:#256b41;--verde-texto:#ffffff;
--profundo:#0a2416;--suave-verde:#1d3325;--capa-fundo:#22301f;color-scheme:dark}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--fundo);color:var(--texto);overflow-x:clip;
font-family:Archivo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.6;
-webkit-font-smoothing:antialiased}
a{color:var(--verde)}img{max-width:100%}
:focus-visible{outline:3px solid var(--verde);outline-offset:3px;border-radius:6px}
.envoltura{width:min(1180px,100% - 40px);margin-inline:auto}
.topo{border-bottom:1px solid var(--linha)}
.topo-inner{min-height:68px;display:flex;align-items:center;gap:26px;flex-wrap:wrap;padding-block:8px}
.marca{display:inline-flex;align-items:center;gap:10px;text-decoration:none;color:var(--texto)}
.marca img{width:34px;height:34px;border-radius:9px;display:block}
.marca .nome{font-family:Fraunces,Georgia,serif;font-size:26px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca .nome em{font-style:italic;color:var(--verde)}
.topo nav{margin-left:auto;display:flex;flex-wrap:wrap;gap:4px 20px}
.topo nav a{color:var(--suave);text-decoration:none;font-weight:650;font-size:15px;padding:8px 2px}
.topo nav a:hover{color:var(--verde);text-decoration:underline;text-underline-offset:5px}
.topo nav a[aria-current]{color:var(--verde);text-decoration:underline;text-underline-offset:5px}
.migalha{font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.08em;
text-transform:uppercase;color:var(--suave);margin:26px 0 0;overflow-wrap:anywhere}
.migalha a{color:var(--verde);text-decoration:underline;text-underline-offset:3px}.migalha a:hover{text-decoration:underline}
.sobrelinha{font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:500;
letter-spacing:.18em;text-transform:uppercase;color:var(--verde);margin:0 0 12px}
h1,h2,h3{font-family:Fraunces,Georgia,serif;letter-spacing:-.025em;text-wrap:balance}
h1{font-size:clamp(38px,6vw,64px);line-height:1.02;margin:0 0 14px;font-weight:900}
h1 em,h2 em{font-style:italic;color:var(--verde)}
.lede{font-size:19px;line-height:1.55;color:var(--suave);max-width:62ch;margin:0}
.cabeca{padding-block:34px 8px;max-width:80ch}
.acoes{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 6px}
.botao{display:inline-flex;align-items:center;justify-content:center;min-height:50px;
padding:12px 24px;border-radius:999px;font-weight:750;font-size:15.5px;text-decoration:none;
border:1.5px solid var(--verde-fundo);background:var(--verde-fundo);color:var(--verde-texto)}
.botao:hover{background:var(--verde2);color:var(--verde-texto)}
.botao.claro{background:transparent;color:var(--texto);border-color:var(--linha-forte)}
.botao.claro:hover{border-color:var(--verde);color:var(--verde);background:transparent}
.criterio{margin:26px 0 0;padding:16px 20px;border-left:3px solid var(--verde);
background:var(--suave-verde);border-radius:0 12px 12px 0;font-size:15.5px;line-height:1.65;max-width:74ch}
.criterio p{margin:0 0 8px}.criterio p:last-child{margin:0}
.resumo-trilha{margin:30px 0 6px;padding:20px 22px;border:1px solid var(--linha);
border-radius:18px;background:var(--superficie);max-width:820px}
.resumo-trilha .linha{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:baseline;justify-content:space-between}
.resumo-trilha strong{font-family:Fraunces,Georgia,serif;font-size:21px}
.resumo-trilha .conta{font-family:"IBM Plex Mono",monospace;font-size:13px;color:var(--suave)}
.segmentos{display:flex;gap:6px;margin:14px 0 10px}
.segmentos i{flex:1;height:9px;border-radius:99px;background:var(--superficie2);border:1px solid var(--linha)}
.segmentos i.lido{background:var(--verde-fundo);border-color:var(--verde-fundo)}
.segmentos i.lendo{background:linear-gradient(90deg,var(--verde-fundo) 50%,var(--superficie2) 50%)}
.resumo-trilha p{margin:0;color:var(--suave);font-size:15px;line-height:1.6}
.resumo-trilha p a{font-weight:700}
.passos{list-style:none;margin:18px 0 0;padding:0;max-width:920px}
.passo{display:grid;grid-template-columns:64px 118px minmax(0,1fr);gap:22px;
padding:30px 0;border-bottom:1px solid var(--linha);align-items:start}
.passo:last-child{border-bottom:0}
.passo .num{font-family:Fraunces,Georgia,serif;font-size:44px;font-weight:900;line-height:1;
color:var(--verde);text-align:center;padding-top:6px}
.passo .num small{display:block;font-family:"IBM Plex Mono",monospace;font-size:10.5px;
font-weight:500;letter-spacing:.14em;text-transform:uppercase;color:var(--suave);margin-top:8px}
.passo .capa{display:block}
.passo .capa img{display:block;width:118px;height:auto;aspect-ratio:2/3;object-fit:contain;
border-radius:5px 11px 11px 5px;background:var(--capa-fundo);border:1px solid var(--linha);
box-shadow:0 16px 30px -16px rgba(18,38,25,.55)}
.passo h2{font-size:clamp(24px,3.4vw,32px);line-height:1.12;margin:0 0 4px;font-weight:800}
.passo h2 a{color:var(--texto);text-decoration:none}
.passo h2 a:hover{color:var(--verde);text-decoration:underline;text-underline-offset:4px}
.passo .autor{margin:0 0 12px;color:var(--suave);font-size:15.5px}
.passo .autor a{font-weight:700;text-decoration:none}.passo .autor a:hover{text-decoration:underline}
.passo .porque{margin:0 0 10px;font-size:16.5px;line-height:1.7;max-width:66ch}
.passo .repare{margin:0 0 16px;color:var(--suave);font-size:15px;line-height:1.65;max-width:66ch}
.passo .repare strong{color:var(--verde)}
.estado-linha{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center}
.selo-estado{display:inline-flex;align-items:center;gap:7px;padding:6px 13px;border-radius:999px;
background:var(--suave-verde);color:var(--verde);font-weight:750;font-size:13.5px;line-height:1.2}
.selo-estado[hidden]{display:none}
.marcar{display:flex;flex-wrap:wrap;gap:8px}
.marcar button{min-height:42px;padding:9px 16px;border-radius:999px;cursor:pointer;
border:1.5px solid var(--linha-forte);background:transparent;color:var(--texto);
font:inherit;font-weight:700;font-size:14px;transition:border-color .16s ease,color .16s ease,background .16s ease}
.marcar button:hover{border-color:var(--verde);color:var(--verde)}
.marcar button[aria-pressed="true"]{background:var(--verde-fundo);border-color:var(--verde-fundo);color:var(--verde-texto)}
.abrir-livro{font-weight:750;font-size:14.5px;text-decoration:none}
.abrir-livro:hover{text-decoration:underline;text-underline-offset:4px}
.grade-trilhas{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:36px 0 8px}
.cartao-trilha{display:grid;gap:12px;padding:24px;border:1px solid var(--linha);border-radius:20px;
background:var(--superficie);text-decoration:none;color:var(--texto);
transition:border-color .2s ease,transform .2s ease}
.cartao-trilha:hover{border-color:var(--verde);transform:translateY(-2px)}
.cartao-trilha .topo-cartao{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;justify-content:space-between}
.cartao-trilha h2{font-size:26px;margin:0;line-height:1.12}
.cartao-trilha .conta{padding:4px 11px;border-radius:999px;background:var(--suave-verde);color:var(--verde);
font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:600;white-space:nowrap}
.cartao-trilha p{margin:0;color:var(--suave);font-size:15px;line-height:1.6}
.cartao-trilha .capas{display:flex;padding-left:14px}
.cartao-trilha .capas img{width:56px;height:auto;aspect-ratio:2/3;object-fit:contain;display:block;
border-radius:4px;border:1px solid var(--linha);margin-left:-14px;background:var(--capa-fundo);
box-shadow:0 12px 22px -12px rgba(18,38,25,.5)}
.cartao-trilha .capas img:nth-child(2){transform:rotate(2deg) translateY(3px)}
.cartao-trilha .capas img:nth-child(3){transform:rotate(-2deg)}
.cartao-trilha .progresso-txt{font-size:14px;font-weight:700;color:var(--verde)}
.secao{border-top:1px solid var(--linha);padding-block:30px 6px;max-width:820px;margin-top:36px}
.secao h2{font-size:clamp(27px,3.6vw,36px);line-height:1.1;margin:0 0 14px;font-weight:800}
.secao p{font-size:16.5px;line-height:1.75;margin:0 0 14px}
.outras{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.outras a{display:inline-flex;align-items:center;min-height:42px;padding:8px 16px;
border:1.5px solid var(--linha-forte);border-radius:999px;text-decoration:none;font-weight:700;font-size:15px;color:var(--texto)}
.outras a:hover{border-color:var(--verde);color:var(--verde)}
footer{background:var(--profundo);color:#fffdf7;margin-top:70px}
.rodape{padding-block:38px 30px;display:grid;gap:20px}
.marca-rodape{font-family:Fraunces,Georgia,serif;font-size:30px;font-weight:900;letter-spacing:-.03em}
.marca-rodape em{font-style:italic;color:#a8dcb8}
footer nav{display:flex;flex-wrap:wrap;gap:6px 24px}
footer nav a{color:rgba(255,253,247,.85);text-decoration:none;font-weight:650;padding:6px 0}
footer nav a:hover{color:#fff;text-decoration:underline;text-underline-offset:5px}
.rodape p{color:rgba(255,253,247,.78);margin:0;max-width:70ch}
@media(max-width:820px){
  .envoltura{width:min(1180px,100% - 32px)}
  .topo nav{margin-left:0}
  .grade-trilhas{grid-template-columns:1fr}
  .passo{grid-template-columns:44px 84px minmax(0,1fr);gap:14px;padding:24px 0}
  .passo .num{font-size:32px}
  .passo .capa img{width:84px}
}
@media(max-width:520px){
  .passo{grid-template-columns:40px minmax(0,1fr)}
  .passo .capa{grid-column:2}
  .passo .capa img{width:96px}
  .passo .corpo{grid-column:2}
}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}
  .cartao-trilha,.marcar button{transition:none}}

/* ===== Padrão único da casa (2026-12-23): header, rodapé e tema
   idênticos aos do início em toda página estática. ===== */
@font-face{font-family:Archivo;font-style:normal;font-weight:400 700;font-display:swap;src:url(/fontes/archivo-latin.woff2) format("woff2")}
@font-face{font-family:Fraunces;font-style:normal;font-weight:500 900;font-display:swap;src:url(/fontes/fraunces-latin.woff2) format("woff2")}
@font-face{font-family:Fraunces;font-style:italic;font-weight:500 700;font-display:swap;src:url(/fontes/fraunces-italico-latin.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-style:normal;font-weight:400 500;font-display:swap;src:url(/fontes/ibm-plex-mono-400-latin.woff2) format("woff2")}
:root{--fundo:#f6f1e6;--fundo-2:#eee6d4;--superficie:#fffdf7;--superficie2:#f0e8d7;--superficie-2:#f0e8d7;
--texto:#17211a;--suave:#5d685e;--texto-suave:#5d685e;--linha:rgba(23,33,26,.14);--linha-forte:rgba(23,33,26,.28);
--verde:#14532d;--verde2:#1f6a3d;--verde-2:#1f6a3d;--verde-fundo:#14532d;--verde-fundo-hover:#1f6a3d;
--profundo:#0c2d1b;--verde-profundo:#0c2d1b;--suave-verde:#dcead9;--verde-suave:#dcead9;--capa-fundo:#e9dfc9;
--ouro-botao:#6b4707;--ouro-fundo:#8a5c0d;--ouro-texto:#ffffff;color-scheme:light}
:root[data-tema="escuro"]{--fundo:#0d140f;--fundo-2:#121c15;--superficie:#162019;--superficie2:#1d2a20;--superficie-2:#1d2a20;
--texto:#f1ebdb;--suave:#aeb9aa;--texto-suave:#aeb9aa;--linha:rgba(241,235,219,.15);--linha-forte:rgba(241,235,219,.32);
--verde:#7fc79a;--verde2:#2e8a52;--verde-2:#2e8a52;--verde-fundo:#256b41;--verde-fundo-hover:#1f5c37;
--profundo:#0a2416;--verde-profundo:#0a2416;--suave-verde:#1d3325;--verde-suave:#1d3325;--capa-fundo:#223026;
--ouro-botao:#e8b95c;--ouro-fundo:#d9a441;--ouro-texto:#2a1e05;color-scheme:dark}
@media(prefers-color-scheme:dark){:root:not([data-tema="claro"]){--fundo:#0d140f;--fundo-2:#121c15;--superficie:#162019;--superficie2:#1d2a20;--superficie-2:#1d2a20;
--texto:#f1ebdb;--suave:#aeb9aa;--texto-suave:#aeb9aa;--linha:rgba(241,235,219,.15);--linha-forte:rgba(241,235,219,.32);
--verde:#7fc79a;--verde2:#2e8a52;--verde-2:#2e8a52;--verde-fundo:#256b41;--verde-fundo-hover:#1f5c37;
--profundo:#0a2416;--verde-profundo:#0a2416;--suave-verde:#1d3325;--verde-suave:#1d3325;--capa-fundo:#223026;
--ouro-botao:#e8b95c;--ouro-fundo:#d9a441;--ouro-texto:#2a1e05;color-scheme:dark}}
body{background:var(--fundo);color:var(--texto);transition:background .25s ease,color .25s ease}
*{box-sizing:border-box}
.envoltura{width:min(1280px,100% - 40px);margin-inline:auto}
.tema p,details p{color:var(--texto-suave)}
.capa img,.rel-card img{background:var(--capa-fundo)}
.botao{background:var(--verde-fundo);border-color:var(--verde-fundo);color:#fff}
.botao:hover{background:var(--verde-fundo-hover)}
.botao.claro{background:transparent;color:var(--texto);border-color:var(--linha-forte)}
.botao.claro:hover{border-color:var(--verde);color:var(--verde)}
.cartao-contato{background:var(--verde-profundo)}
.pagina-texto{padding-bottom:0}
/* header igual ao do início */
.topo{position:sticky;top:0;z-index:60;border-bottom:1px solid var(--linha);
background:color-mix(in srgb,var(--fundo) 97%,transparent);
backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);transition:box-shadow .25s ease}
.topo.rolado{box-shadow:0 18px 36px -28px rgba(10,30,18,.5)}
.topo-inner{min-height:78px;display:flex;align-items:center;gap:clamp(16px,2vw,28px);flex-wrap:nowrap;padding-block:0}
.marca{display:inline-flex;align-items:center;gap:12px;text-decoration:none;flex:none;border-radius:14px;color:var(--texto)}
.marca img{width:40px;height:40px;border-radius:11px;display:block;border:1px solid var(--linha)}
.marca-texto{display:grid;align-items:center}
.marca .nome{font-family:Fraunces,Georgia,serif;font-size:28px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca .nome em{font-style:italic;font-weight:700;color:var(--verde)}
.topo nav{margin-left:auto;display:flex;align-items:center;gap:10px;flex-wrap:nowrap}
.nav-grupo{display:flex;align-items:center;gap:2px}
.nav-grupo+.nav-grupo{padding-left:11px;border-left:1px solid var(--linha)}
.nav-rotulo{display:none}
.nav-grupo>a{display:inline-flex;align-items:center;text-decoration:none;white-space:nowrap;font-weight:650;
font-size:14.5px;line-height:1;color:var(--texto-suave);padding:10px 8px;border-radius:999px;
transition:color .16s ease,background .16s ease,transform .16s ease}
.nav-grupo>a:hover{color:var(--texto);background:var(--superficie-2);transform:translateY(-1px)}
.nav-grupo>a[aria-current="page"]{background:var(--verde-fundo);color:#fff}
.topo-acoes{display:flex;align-items:center;gap:7px;margin-left:2px;padding-left:11px;border-left:1px solid var(--linha)}
.topo .botao-conta{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:10px 13px;
border-radius:999px;white-space:nowrap;text-decoration:none;border:1.5px solid var(--linha-forte);
background:var(--superficie);color:var(--texto);font-weight:750;font-size:14.5px;line-height:1;
transition:border-color .16s ease,color .16s ease,background .16s ease,transform .16s ease}
.topo .botao-conta:hover{border-color:var(--verde);color:var(--verde);transform:translateY(-1px)}
.topo .botao-conta.logado,.topo .botao-criar{background:var(--verde-fundo);border-color:var(--verde-fundo);color:#fff}
.topo .botao-conta.logado:hover,.topo .botao-criar:hover{background:var(--verde-fundo-hover);border-color:var(--verde-fundo-hover);color:#fff}
.topo .botao-apoiar{gap:7px;border-color:color-mix(in srgb,var(--ouro-botao) 62%,transparent);
background:color-mix(in srgb,var(--ouro-botao) 10%,var(--superficie));color:var(--ouro-botao)}
.topo .botao-apoiar svg{width:16px;height:16px;flex:none}
.topo .botao-apoiar:hover{border-color:var(--ouro-botao);color:var(--ouro-botao);
background:color-mix(in srgb,var(--ouro-botao) 18%,var(--superficie))}
.controle-tema{display:inline-flex;gap:2px;padding:3px;border:1px solid var(--linha);border-radius:999px;background:var(--superficie);flex:none}
.controle-tema button{width:34px;height:34px;display:grid;place-items:center;border:0;border-radius:999px;
background:transparent;color:var(--texto-suave);cursor:pointer;transition:background .16s ease,color .16s ease}
.controle-tema button:hover{color:var(--texto);background:var(--superficie-2)}
.controle-tema button[aria-pressed="true"]{background:var(--verde-fundo);color:#fff}
.controle-tema svg{width:16px;height:16px}
.botao-menu{display:none}
@media(max-width:1180px){.topo nav{gap:12px}.nav-grupo+.nav-grupo{padding-left:12px}
.nav-grupo>a{padding:10px 9px;font-size:14px}.topo-acoes{gap:8px;padding-left:12px}
.topo .botao-conta{padding:10px 14px}.controle-tema button{width:34px;height:34px}}
@media(max-width:1024px){
.topo-inner{min-height:66px;gap:14px}
.marca img{width:36px;height:36px}.marca .nome{font-size:25px}
.botao-menu{margin-left:auto;display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:10px 16px;
border:1.5px solid var(--linha-forte);border-radius:999px;background:var(--superficie);color:var(--texto);
font-weight:750;font-size:14.5px;font-family:inherit;cursor:pointer}
.botao-menu .hamb{display:grid;gap:4px;width:18px}
.botao-menu .hamb i{display:block;height:2px;border-radius:2px;background:currentColor;transition:transform .2s ease,opacity .2s ease}
.topo.menu-aberto .hamb i:nth-child(1){transform:translateY(6px) rotate(45deg)}
.topo.menu-aberto .hamb i:nth-child(2){opacity:0}
.topo.menu-aberto .hamb i:nth-child(3){transform:translateY(-6px) rotate(-45deg)}
.topo nav{position:absolute;left:0;right:0;top:100%;display:none;flex-direction:column;align-items:stretch;
gap:2px;margin:0;padding:8px 18px 20px;max-height:calc(100dvh - 66px);overflow-y:auto;
background:var(--fundo);border-bottom:1px solid var(--linha);box-shadow:0 34px 48px -30px rgba(10,30,18,.55)}
.topo.menu-aberto nav{display:flex}
.nav-grupo{flex-direction:column;align-items:stretch;gap:2px;padding:10px 0 6px}
.nav-grupo+.nav-grupo{padding-left:0;border-left:0;border-top:1px solid var(--linha)}
.nav-rotulo{display:block;padding:2px 12px 8px;font-family:"IBM Plex Mono",monospace;font-size:10.5px;
font-weight:500;letter-spacing:.18em;text-transform:uppercase;color:var(--verde)}
.nav-grupo>a{min-height:50px;padding:12px;border-radius:14px;font-family:Fraunces,Georgia,serif;
font-size:21px;font-weight:700;color:var(--texto)}
.nav-grupo>a:hover{transform:none;background:var(--superficie-2)}
.nav-grupo>a[aria-current="page"]{background:var(--verde-suave);color:var(--verde)}
.topo-acoes{flex-wrap:wrap;gap:10px;margin:10px 0 0;padding:16px 0 2px;border-left:0;border-top:1px solid var(--linha)}
.topo .botao-conta{flex:1 1 140px;min-height:50px;font-size:15.5px}
.controle-tema{margin-left:auto}.controle-tema button{width:42px;height:42px}}
/* rodapé igual ao do início */
footer{background:var(--verde-profundo);color:#fffdf7;margin-top:64px}
.linha-rodape{display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:36px 32px;
align-items:start;padding-block:48px 40px}
.rodape-org-marca{grid-column:span 2;min-width:0;padding-right:12px}
.marca-rodape{font-family:Fraunces,Georgia,serif;font-size:32px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca-rodape em{font-style:italic;color:#a8dcb8}
.rodape-org-frase{margin:14px 0 0;max-width:34ch;color:rgba(255,253,247,.72);line-height:1.6;font-size:15px}
.rodape-org-formatos{margin:18px 0 0;font-family:"IBM Plex Mono",monospace;font-size:11px;
letter-spacing:.14em;text-transform:uppercase;color:#a8dcb8}
.rodape-org-grupo{min-width:0}
.rodape-org-grupo h2{margin:4px 0 14px;font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:600;
letter-spacing:.16em;text-transform:uppercase;color:#a8dcb8;padding-bottom:10px;
border-bottom:1px solid rgba(168,220,184,.28)}
.rodape-org-grupo h2 .rodape-org-num{color:rgba(255,253,247,.68);margin-right:8px}
.rodape-org-grupo ul{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.rodape-org-grupo a{display:inline-flex;align-items:center;min-height:40px;padding:4px 0;
color:rgba(255,253,247,.8);text-decoration:none;font-weight:600;font-size:15px;transition:color .16s ease}
.rodape-org-grupo a:hover{color:#fff;text-decoration:underline;text-underline-offset:5px}
.rodape-org-grupo a:focus-visible{outline:2px solid #a8dcb8;outline-offset:3px;border-radius:4px}
.rodape-org-grupo a[hidden]{display:none}
.rodape-credito{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;padding-block:20px;
border-top:1px solid rgba(255,255,255,.15);color:rgba(255,253,247,.58);font-size:13px}
@media(max-width:820px){.envoltura{width:min(1280px,100% - 32px)}
.linha-rodape{gap:28px 20px;padding-block:40px 32px}
.rodape-org-marca{grid-column:1/-1}}
@media(prefers-reduced-motion:reduce){.topo,.topo nav a,.topo .botao-conta{transition:none}}

/* ===== Navegacao enxuta (2026-12-24): header com o essencial,
   Minha leitura num painel rotulado, rodape em tres grupos. ===== */
.topo-inner{min-height:70px}
.nav-leitura{position:relative}
.nav-abrir{display:inline-flex;align-items:center;gap:5px;border:0;background:transparent;cursor:pointer;
  font:inherit;font-weight:650;font-size:14.5px;line-height:1;color:var(--texto-suave);
  padding:10px 8px;border-radius:999px;white-space:nowrap;
  transition:color .16s ease,background .16s ease}
.nav-abrir svg{width:14px;height:14px;flex:none;transition:transform .18s ease}
.nav-abrir:hover{color:var(--texto);background:var(--superficie-2)}
.nav-leitura.aberto .nav-abrir{color:var(--texto);background:var(--superficie-2)}
.nav-leitura.aberto .nav-abrir svg{transform:rotate(180deg)}
.nav-leitura:has(.nav-painel a[aria-current="page"]) .nav-abrir{background:var(--verde-fundo);color:#fff}
.nav-painel{position:absolute;top:calc(100% + 14px);right:0;width:308px;max-width:calc(100vw - 32px);
  display:grid;gap:2px;padding:8px;background:var(--superficie);border:1px solid var(--linha);
  border-radius:18px;box-shadow:0 34px 54px -28px rgba(10,30,18,.5);z-index:70;
  opacity:0;visibility:hidden;transform:translateY(-5px);
  transition:opacity .18s ease,transform .18s ease,visibility .18s}
.nav-leitura.aberto .nav-painel{opacity:1;visibility:visible;transform:none}
.nav-painel a{display:grid;gap:2px;padding:10px 12px;border-radius:12px;text-decoration:none;
  transition:background .14s ease}
.nav-painel a:hover{background:var(--superficie-2)}
.nav-item-nome{font-weight:700;font-size:15px;color:var(--texto);line-height:1.25}
.nav-item-desc{font-size:13px;color:var(--texto-suave);line-height:1.4}
.nav-painel a[aria-current="page"]{background:var(--verde-suave)}
.nav-painel a[aria-current="page"] .nav-item-nome{color:var(--verde)}
.linha-rodape{grid-template-columns:minmax(240px,1.5fr) 1fr 1fr 1fr;gap:36px 40px}
.rodape-org-marca{grid-column:auto}
.rodape-org-grupo h2{border-bottom:0;padding-bottom:0;margin-bottom:10px}
.rodape-org-grupo li:has(>a[hidden]){display:none}
@media(max-width:1024px){
  .topo-inner{min-height:64px}
  .nav-abrir{display:none}
  .nav-painel{position:static;width:auto;max-width:none;padding:0;background:transparent;border:0;
    border-radius:0;box-shadow:none;opacity:1;visibility:visible;transform:none;gap:2px}
  .nav-painel a{min-height:50px;padding:9px 12px;border-radius:14px;gap:1px}
  .nav-item-nome{font-family:Fraunces,Georgia,serif;font-size:21px;font-weight:700}
  .nav-item-desc{font-size:13.5px}
  .nav-painel a:hover{background:var(--superficie-2)}
  .linha-rodape{grid-template-columns:1fr 1fr;gap:30px 24px;padding-block:38px 30px}
  .rodape-org-marca{grid-column:1/-1}
  .linha-rodape>.rodape-org-grupo:last-child{grid-column:1/-1}
  .linha-rodape>.rodape-org-grupo:last-child ul{grid-template-columns:1fr 1fr;column-gap:24px}
}
@media(max-width:430px){
  .linha-rodape{gap:26px 18px}
  .rodape-org-grupo a{font-size:14.5px}
}
@media(prefers-reduced-motion:reduce){
  .nav-painel,.nav-abrir,.nav-abrir svg{transition:none}
}
"""

JS_ESTADO = """
<script>
(function(){
  try{var tema=localStorage.getItem("unlibrary-tema");
    if(tema==="claro"||tema==="escuro")document.documentElement.dataset.tema=tema;}catch(e){}
  var mapa=function(chave){try{var v=JSON.parse(localStorage.getItem(chave));
    return v&&typeof v==="object"&&!Array.isArray(v)?v:{};}catch(e){return{};}};
  var lista=function(){try{var v=JSON.parse(localStorage.getItem("unlibrary-estante-v2"));
    return Array.isArray(v)?v:[];}catch(e){return[];}};
  var instante=function(v){if(typeof v==="number"&&isFinite(v))return v;
    var t=Date.parse(v||"");return isNaN(t)?0:t;};
  function estadoDe(slug){
    var salvo=mapa("unlib-estante-estado")[slug]||{};
    var prog=mapa("unlib-progresso")[slug]||{};
    var pct=Math.max(0,Math.min(100,Math.round(Number(prog.pct)||0)));
    var estado=null;
    if(["quero-ler","lendo","lido"].indexOf(salvo.estado)>=0&&
       instante(salvo.atualizado)>=instante(prog.atualizado))estado=salvo.estado;
    else if(pct>=100)estado="lido";
    else if(pct>0)estado="lendo";
    else if(["quero-ler","lendo","lido"].indexOf(salvo.estado)>=0)estado=salvo.estado;
    return {naEstante:lista().indexOf(slug)>=0,estado:estado,pct:pct,
      kindle:!!mapa("unlib-no-kindle")[slug]};
  }
  function rotulo(info){
    if(!info.naEstante&&!info.estado)return "";
    if(info.estado==="lido")return "Lido \\u2713";
    if(info.estado==="lendo"){
      if(info.pct>0&&info.pct<100)return "Lendo \\u00b7 "+info.pct+"%";
      return info.kindle?"No seu Kindle \\u00b7 lendo":"Lendo";
    }
    return "Quero ler \\u00b7 na estante";
  }
  function marcar(slug,estado){
    var estante=lista();
    if(estante.indexOf(slug)<0){estante.push(slug);
      try{localStorage.setItem("unlibrary-estante-v2",JSON.stringify(estante));}catch(e){}}
    var agora=Date.now();
    var estados=mapa("unlib-estante-estado");
    estados[slug]={estado:estado,atualizado:agora};
    try{localStorage.setItem("unlib-estante-estado",JSON.stringify(estados));}catch(e){}
    var progressos=mapa("unlib-progresso");
    var anterior=progressos[slug]||{};
    var pct=estado==="lido"?100:estado==="quero-ler"?0:
      Math.min(99,Math.max(0,Math.round(Number(anterior.pct)||0)));
    progressos[slug]={cap:anterior.cap!=null?anterior.cap:null,
      total:anterior.total!=null?anterior.total:null,pct:pct,atualizado:agora,
      fonte:anterior.fonte||null};
    if(anterior.pos!=null)progressos[slug].pos=anterior.pos;
    if(anterior.rolagem!=null)progressos[slug].rolagem=anterior.rolagem;
    try{localStorage.setItem("unlib-progresso",JSON.stringify(progressos));}catch(e){}
    if(estado==="lido"){
      var concluidos=mapa("unlib-concluidos");
      if(!concluidos[slug]){concluidos[slug]=new Date(agora).toISOString();
        try{localStorage.setItem("unlib-concluidos",JSON.stringify(concluidos));}catch(e){}}
      try{var dias=JSON.parse(localStorage.getItem("unlib-dias-leitura"))||[];
        var hoje=new Date();var iso=hoje.getFullYear()+"-"+
          String(hoje.getMonth()+1).padStart(2,"0")+"-"+String(hoje.getDate()).padStart(2,"0");
        if(dias.indexOf(iso)<0){dias.push(iso);
          localStorage.setItem("unlib-dias-leitura",JSON.stringify(dias.sort()));}}catch(e){}
    }else{
      var c2=mapa("unlib-concluidos");
      if(c2[slug]){delete c2[slug];
        try{localStorage.setItem("unlib-concluidos",JSON.stringify(c2));}catch(e){}}
    }
    pintar();
  }
  function pintar(){
    document.querySelectorAll("[data-passo]").forEach(function(el){
      var slug=el.getAttribute("data-passo"),info=estadoDe(slug);
      var selo=el.querySelector("[data-selo]");
      if(selo){var txt=rotulo(info);selo.textContent=txt;selo.hidden=!txt;}
      el.querySelectorAll("[data-marcar]").forEach(function(b){
        var ativo=info.naEstante&&info.estado===b.getAttribute("data-marcar");
        b.setAttribute("aria-pressed",String(!!ativo));});
    });
    document.querySelectorAll("[data-resumo]").forEach(function(caixa){
      var slugs=caixa.getAttribute("data-resumo").split(",");
      var lidos=0,lendo=0,proximo=null;
      slugs.forEach(function(slug,i){var info=estadoDe(slug);
        var seg=caixa.querySelectorAll(".segmentos i")[i];
        if(info.estado==="lido"&&info.naEstante){lidos++;if(seg)seg.className="lido";}
        else if(info.estado==="lendo"){lendo++;if(seg)seg.className="lendo";
          if(!proximo)proximo=slug;}
        else{if(seg)seg.className="";if(!proximo)proximo=slug;}});
      var conta=caixa.querySelector("[data-conta]");
      if(conta)conta.textContent=lidos+" de "+slugs.length+" lidos"+
        (lendo?" \\u00b7 "+lendo+" em andamento":"");
      var txt=caixa.querySelector("[data-proximo]");
      if(txt){
        if(lidos===slugs.length)txt.innerHTML="Trilha completa. Todos os "+
          slugs.length+" livros lidos \\u2014 a estante guarda o registro.";
        else if(lidos||lendo){var alvo=caixa.querySelector('[data-titulo-de="'+proximo+'"]');
          txt.innerHTML="Seu pr\\u00f3ximo passo: <a href=\\"/livro/"+proximo+"\\">"+
            (alvo?alvo.textContent:proximo)+"</a>. O progresso vem da sua "+
            "<a href=\\"/estante\\">estante</a>: marcou l\\u00e1, conta aqui.";}
        else txt.innerHTML="Voc\\u00ea ainda n\\u00e3o come\\u00e7ou esta trilha. "+
          "Guarde o primeiro livro na <a href=\\"/estante\\">estante</a> como "+
          "\\u201cquero ler\\u201d e o progresso aparece aqui, passo a passo.";
      }
    });
    document.querySelectorAll("[data-cartao]").forEach(function(cartao){
      var slugs=cartao.getAttribute("data-cartao").split(",");
      var lidos=0,lendo=0;
      slugs.forEach(function(slug){var info=estadoDe(slug);
        if(info.estado==="lido"&&info.naEstante)lidos++;
        else if(info.estado==="lendo")lendo++;});
      var el=cartao.querySelector("[data-progresso]");
      if(!el)return;
      if(lidos===slugs.length)el.textContent="Trilha completa \\u00b7 "+lidos+" de "+slugs.length+" lidos";
      else if(lidos||lendo)el.textContent=lidos+" de "+slugs.length+" lidos"+
        (lendo?" \\u00b7 "+lendo+" em andamento":"");
      else el.textContent="6 passos \\u00b7 na ordem";
      var segs=cartao.querySelectorAll(".segmentos i");
      slugs.forEach(function(slug,i){var info=estadoDe(slug);if(!segs[i])return;
        segs[i].className=info.estado==="lido"&&info.naEstante?"lido":
          info.estado==="lendo"?"lendo":"";});
    });
  }
  document.addEventListener("click",function(ev){
    var b=ev.target.closest&&ev.target.closest("[data-marcar]");
    if(!b)return;
    var passo=b.closest("[data-passo]");
    if(passo)marcar(passo.getAttribute("data-passo"),b.getAttribute("data-marcar"));
  });
  pintar();
})();
</script>
"""

def cabeca(titulo, descricao, url, ld):
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<script src="/assets/conta-cabeca.js?v=1"></script>
<script>try{{var t=localStorage.getItem("unlibrary-tema");if(t==="claro"||t==="escuro")document.documentElement.dataset.tema=t}}catch(e){{}}</script>
<meta name="google-site-verification" content="{VERIF}">
<meta name="google-adsense-account" content="{ADS}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<link rel="icon" href="/favicon-v2.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32-v2.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon-v2.png">
<meta name="theme-color" content="#123524">
<meta property="og:type" content="website">
<meta property="og:site_name" content="UnLibrary">
<meta name="application-name" content="UnLibrary">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-title" content="UnLibrary">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://unlib.vercel.app/compartilhar.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(titulo)}">
<meta name="twitter:description" content="{esc(descricao)}">
<meta name="twitter:image" content="https://unlib.vercel.app/compartilhar.jpg">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<header class="topo">
  <div class="envoltura topo-inner">
    <a class="marca" href="/" aria-label="UnLibrary, página inicial">
      <img src="/icon-96-v2.png" srcset="/icon-96-v2.png 96w, /icon-192-v2.png 192w" sizes="40px" alt="" width="40" height="40">
      <span class="marca-texto">
        <span class="nome"><em>Un</em>Library</span>
      </span>
    </a>
    <button type="button" class="botao-menu" id="botao-menu" aria-expanded="false" aria-controls="menu-principal" aria-label="Abrir menu">
      <span class="hamb" aria-hidden="true"><i></i><i></i><i></i></span>Menu
    </button>
    <nav aria-label="Navegação principal" id="menu-principal">
      <div class="nav-grupo">
        <span class="nav-rotulo" aria-hidden="true">Explorar</span>
        <a href="/acervo" data-rota="acervo">Acervo</a>
        <a href="/colecoes" data-rota="colecoes">Coleções</a>
        <a href="/estante" data-rota="estante">Estante</a>
      </div>
      <div class="nav-grupo nav-leitura">
        <span class="nav-rotulo" aria-hidden="true">Minha leitura</span>
        <button type="button" class="nav-abrir" id="nav-abrir-leitura" aria-expanded="false" aria-haspopup="true" aria-controls="nav-painel-leitura">Minha leitura <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>
        <div class="nav-painel" id="nav-painel-leitura">
          <a href="/trilhas" data-rota="trilhas"><span class="nav-item-nome">Trilhas</span><span class="nav-item-desc">Caminhos de leitura com ordem e progresso</span></a>
          <a href="/listas" data-rota="listas"><span class="nav-item-nome">Listas</span><span class="nav-item-desc">Coleções montadas por você</span></a>
          <a href="/grupos" data-rota="grupos"><span class="nav-item-nome">Grupos</span><span class="nav-item-desc">Leitura com outras pessoas</span></a>
          <a href="/pedidos" data-rota="pedidos"><span class="nav-item-nome">Pedidos</span><span class="nav-item-desc">Peça um livro pro acervo</span></a>
        </div>
      </div>
      <div class="topo-acoes">
        <a href="/apoiar" data-rota="apoiar" class="botao-conta botao-apoiar" aria-label="Apoiar a UnLibrary"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19.5 12.6 12 20l-7.5-7.4A5 5 0 1 1 12 6.2a5 5 0 1 1 7.5 6.4z"/></svg>Apoiar</a>
        <a href="/entrar" data-rota="conta" class="botao-conta" id="link-conta">Entrar</a>
        <a href="/criar-conta" data-rota="conta" class="botao-conta botao-criar" id="link-criar">Criar conta</a>
        <div class="controle-tema" role="group" aria-label="Tema do site">
          <button type="button" data-tema-modo="claro" aria-pressed="false" aria-label="Tema claro" title="Claro">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
          </button>
          <button type="button" data-tema-modo="automatico" aria-pressed="true" aria-label="Tema automático, segue o aparelho" title="Automático">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none"/></svg>
          </button>
          <button type="button" data-tema-modo="escuro" aria-pressed="false" aria-label="Tema escuro" title="Escuro">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/></svg>
          </button>
        </div>
      </div>
    </nav>
  </div>
</header>
"""

RODAPE = """
<footer>
  <div class="envoltura linha-rodape">
    <div class="rodape-org-marca">
      <span class="marca-rodape"><em>Un</em>Library</span>
      <p class="rodape-org-frase">Clássicos na grafia de hoje, para ler onde você estiver.</p>
      <p class="rodape-org-formatos">416 livros · 152 autores</p>
    </div>
    <nav class="rodape-org-grupo" aria-label="Explorar">
      <h2>Explorar</h2>
      <ul>
        <li><a href="/acervo">Acervo</a></li>
        <li><a href="/colecoes">Coleções</a></li>
        <li><a href="/trilhas">Trilhas de leitura</a></li>
        <li><a href="/generos">Gêneros</a></li>
        <li><a href="/comece-aqui">Comece aqui</a></li>
        <li><a href="/paises">Países</a></li>
      </ul>
    </nav>
    <nav class="rodape-org-grupo" aria-label="Sua leitura">
      <h2>Sua leitura</h2>
      <ul>
        <li><a href="/estante">Estante</a></li>
        <li><a href="/listas">Listas</a></li>
        <li><a href="/grupos">Grupos de leitura</a></li>
        <li><a href="/pedidos">Pedir um livro</a></li>
        <li><a href="/entrar" data-rodape-deslogado>Entrar</a></li>
        <li><a href="/criar-conta" data-rodape-deslogado>Criar conta</a></li>
        <li><a href="/conta" data-rodape-logado hidden>Minha conta</a></li>
      </ul>
    </nav>
    <nav class="rodape-org-grupo" aria-label="A UnLibrary">
      <h2>A UnLibrary</h2>
      <ul>
        <li><a href="/sobre">Sobre</a></li>
        <li><a href="/apoiar">Apoiar a UnLibrary</a></li>
        <li><a href="/privacidade">Privacidade</a></li>
        <li><a href="/termos">Termos e Condições</a></li>
      </ul>
    </nav>
  </div>
  <div class="envoltura rodape-credito">
    <span>UnLibrary — edições da casa, livro por livro.</span>
  </div>
</footer>
""" + JS_ESTADO + """
<script src="/assets/pagina-estatica.js" defer></script>
</body>
</html>
"""

def slug_autor(nome):
    import unicodedata
    s = unicodedata.normalize('NFD', nome)
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', s))

# indice de trilhas
cartoes = []
for t in TRILHAS:
    slugs = [s for s, _, _ in t['passos']]
    capas = ''.join(
        f'<img src="/edicoes/{s}-capa.jpg" alt="" width="400" height="600" loading="lazy" decoding="async">'
        for s in slugs[:3])
    cartoes.append(f"""<a class="cartao-trilha" href="/trilha/{t['id']}.html" data-cartao="{','.join(slugs)}">
  <span class="topo-cartao"><h2>{esc(t['titulo'])}</h2><span class="conta">6 livros</span></span>
  <span class="capas" aria-hidden="true">{capas}</span>
  <p>{esc(t['chamada'])}</p>
  <span class="segmentos" aria-hidden="true">{'<i></i>'*6}</span>
  <span class="progresso-txt" data-progresso>6 passos · na ordem</span>
</a>""")

ld_indice = {"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "name": "Trilhas de leitura",
     "url": "https://unlib.vercel.app/trilhas.html",
     "description": "Caminhos de leitura montados à mão com os clássicos do acervo da UnLibrary: ordem pensada, o porquê de cada passo e progresso ligado à sua estante.",
     "inLanguage": "pt-BR"},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": "https://unlib.vercel.app/"},
        {"@type": "ListItem", "position": 2, "name": "Trilhas de leitura", "item": "https://unlib.vercel.app/trilhas.html"}]},
    {"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t['titulo'],
         "url": f"https://unlib.vercel.app/trilha/{t['id']}.html"} for i, t in enumerate(TRILHAS)]}]}

indice = cabeca("Trilhas de leitura | UnLibrary",
    "Oito caminhos de leitura com os clássicos do acervo: Começando por Machado, ficção científica clássica, terror, Sherlock na ordem e mais. Ordem pensada e o porquê de cada passo.",
    "https://unlib.vercel.app/trilhas.html", ld_indice) + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui"><a href="/">Início</a> / Trilhas de leitura</nav>
  <div class="cabeca">
    <p class="sobrelinha">Trilhas de leitura · 8 caminhos · 48 livros</p>
    <h1>Um livro puxa <em>o próximo</em>.</h1>
    <p class="lede">Coleção é prateleira; trilha é caminho. Cada trilha tem seis livros do acervo numa ordem pensada, com o porquê de cada passo e o que reparar na leitura. O progresso acompanha a sua estante: marcou como lido lá, o passo acende aqui.</p>
    <div class="acoes">
      <a class="botao" href="/trilhas">Abrir no site</a>
      <a class="botao claro" href="/colecoes">Ver as coleções</a>
    </div>
  </div>
  <div class="grade-trilhas">
{chr(10).join(cartoes)}
  </div>
  <section class="secao">
    <h2>Como o progresso funciona</h2>
    <p>Cada passo lê o estado do livro na sua estante: quero ler, lendo ou lido. Quem lê no Kindle não fica preso num percentual inventado: o passo mostra “No seu Kindle · lendo” até você marcar como lido. Dá para marcar direto na página de cada trilha, e a estante guarda o registro.</p>
    <p>As trilhas usam só livros reais do acervo de 400, todos com EPUB e PDF de ortografia atualizada e envio direto ao Kindle.</p>
  </section>
</main>
""" + RODAPE
open(os.path.join(OUT, 'trilhas.html'), 'w').write(indice)

# pagina de cada trilha
for t in TRILHAS:
    slugs = [s for s, _, _ in t['passos']]
    url = f"https://unlib.vercel.app/trilha/{t['id']}.html"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": t['titulo'] + " — trilha de leitura",
         "url": url, "description": t['chamada'], "inLanguage": "pt-BR"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": "https://unlib.vercel.app/"},
            {"@type": "ListItem", "position": 2, "name": "Trilhas de leitura", "item": "https://unlib.vercel.app/trilhas.html"},
            {"@type": "ListItem", "position": 3, "name": t['titulo'], "item": url}]},
        {"@type": "ItemList", "name": t['titulo'], "itemListOrder": "https://schema.org/ItemListOrderAscending",
         "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": CAT[s]['titulo'],
             "url": f"https://unlib.vercel.app/livro/{s}.html"} for i, s in enumerate(slugs)]}]}
    passos_html = []
    for i, (slug, porque, repare) in enumerate(t['passos'], 1):
        l = CAT[slug]
        passos_html.append(f"""<li class="passo" data-passo="{slug}">
  <span class="num">{i}<small>passo</small></span>
  <a class="capa" href="/livro/{slug}.html" aria-label="Abrir {esc(l['titulo'])}"><img src="/edicoes/{slug}-capa.jpg" alt="Capa de {esc(l['titulo'])}" width="400" height="600" loading="lazy" decoding="async"></a>
  <div class="corpo">
    <h2><a href="/livro/{slug}.html" data-titulo-de="{slug}">{esc(l['titulo'])}</a></h2>
    <p class="autor"><a href="/autor/{slug_autor(l['autor'])}.html">{esc(l['autor'])}</a> · {ano_txt(l['ano'])} · {esc(l['genero'])}</p>
    <p class="porque">{esc(porque)}</p>
    <p class="repare"><strong>O que reparar:</strong> {esc(repare)}</p>
    <div class="estado-linha">
      <span class="selo-estado" data-selo hidden></span>
      <span class="marcar" role="group" aria-label="Marcar {esc(l['titulo'])} na estante">
        <button type="button" data-marcar="quero-ler" aria-pressed="false">Quero ler</button>
        <button type="button" data-marcar="lendo" aria-pressed="false">Estou lendo</button>
        <button type="button" data-marcar="lido" aria-pressed="false">Já li</button>
      </span>
      <a class="abrir-livro" href="/livro/{slug}">Abrir o livro ›</a>
    </div>
  </div>
</li>""")
    outras = ''.join(f'<a href="/trilha/{o["id"]}.html">{esc(o["titulo"])}</a>'
                     for o in TRILHAS if o['id'] != t['id'])
    pagina = cabeca(f"{t['titulo']} — trilha de leitura | UnLibrary", t['chamada'], url, ld) + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui"><a href="/">Início</a> / <a href="/trilhas">Trilhas de leitura</a> / {esc(t['titulo'])}</nav>
  <div class="cabeca">
    <p class="sobrelinha">Trilha de leitura · 6 passos</p>
    <h1>{esc(t['titulo'])}</h1>
    <p class="lede">{esc(t['chamada'])}</p>
    <div class="criterio">
      <p><strong>Para quem:</strong> {esc(t['para_quem'])}</p>
      <p><strong>Por que nesta ordem:</strong> {esc(t['ordem'])}</p>
    </div>
    <div class="resumo-trilha" data-resumo="{','.join(slugs)}">
      <div class="linha"><strong>Seu progresso</strong><span class="conta" data-conta>0 de 6 lidos</span></div>
      <div class="segmentos" aria-hidden="true">{'<i></i>'*6}</div>
      <p data-proximo>Você ainda não começou esta trilha. Guarde o primeiro livro na <a href="/estante">estante</a> como “quero ler” e o progresso aparece aqui, passo a passo.</p>
    </div>
    <div class="acoes">
      <a class="botao" href="/trilha/{t['id']}">Abrir no site</a>
      <a class="botao claro" href="/trilhas">Todas as trilhas</a>
    </div>
  </div>
  <ol class="passos">
{chr(10).join(passos_html)}
  </ol>
  <section class="secao">
    <h2>Depois desta, <em>outra trilha</em></h2>
    <div class="outras">{outras}</div>
    <p>Todos os livros das trilhas estão no acervo da UnLibrary, na grafia atual, para ler no navegador ou baixar.</p>
  </section>
</main>
""" + RODAPE
    open(os.path.join(OUT, 'trilha', t['id'] + '.html'), 'w').write(pagina)

print('trilhas.json + trilhas.html +', len(TRILHAS), 'paginas de trilha geradas')
