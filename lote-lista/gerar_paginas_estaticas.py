#!/usr/bin/env python3
"""Gera as páginas estáticas indexáveis da UnLibrary.

Fonte de verdade: site/catalogo.json (416 livros, com sinopse, temas,
personagens, FAQ e bio do autor) e site/descobertas.json (coleções).
Nada aqui inventa texto de livro: cada página monta o que já existe no
catálogo. As páginas institucionais (sobre/privacidade/termos)
têm copy própria neste arquivo, escrita a partir do que o site faz de
verdade (conta, estante, progresso, comentários, localStorage, Supabase
e Vercel como processadores).

Saídas:
  site/livro/<slug>.html   página substancial de cada livro (sem redirect)
  site/sobre.html, site/privacidade.html, site/termos.html (sem pagina de contato, decisao do dono)
  site/sitemap.xml         estendido (nunca remove URL que já estava lá)

Uso: python3 lote-lista/gerar_paginas_estaticas.py [--raiz <repo>]
Idempotente: rodar de novo com os mesmos dados gera os mesmos arquivos.
"""
import argparse
import html
import json
import re
import unicodedata
from pathlib import Path

BASE = "https://unlib.vercel.app"
EMAIL = "envios.unlibrary@outlook.com"
META_VERIFICACAO = "D_zBtfDTcrhJIURleDHkSQRISozygxSeMiE0jfKStW8"
META_ADSENSE = "ca-pub-8923037253221093"
DATA_REVISAO = "22 de dezembro de 2026"
LASTMOD = "2026-12-22"

CSS = """
:root{--fundo:#f6f1e6;--superficie:#fffdf7;--superficie2:#f0e8d7;--texto:#17211a;
--suave:#5d685e;--linha:rgba(23,33,26,.16);--verde:#14532d;--verde2:#1f6a3d;
--profundo:#0c2d1b;--suave-verde:#dcead9;color-scheme:light}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--fundo);color:var(--texto);overflow-x:clip;
font-family:Archivo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.6;
-webkit-font-smoothing:antialiased}
a{color:var(--verde)}img{max-width:100%}
:focus-visible{outline:3px solid rgba(20,83,45,.55);outline-offset:3px;border-radius:6px}
.envoltura{width:min(1180px,100% - 40px);margin-inline:auto}
.topo{border-bottom:1px solid var(--linha);background:rgba(246,241,230,.94)}
.topo-inner{min-height:68px;display:flex;align-items:center;gap:26px;flex-wrap:wrap;padding-block:8px}
.marca{display:inline-flex;align-items:center;gap:10px;text-decoration:none;color:var(--texto)}
.marca img{width:34px;height:34px;border-radius:9px;display:block}
.marca .nome{font-family:Fraunces,Georgia,serif;font-size:26px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca .nome em{font-style:italic;color:var(--verde)}
.topo nav{margin-left:auto;display:flex;flex-wrap:wrap;gap:4px 20px}
.topo nav a{color:var(--suave);text-decoration:none;font-weight:650;font-size:15px;padding:8px 2px}
.topo nav a:hover{color:var(--verde);text-decoration:underline;text-underline-offset:5px}
.migalha{font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.08em;
text-transform:uppercase;color:var(--suave);margin:26px 0 0;overflow-wrap:anywhere}
.migalha a{color:var(--verde);text-decoration:underline;text-underline-offset:3px}.migalha a:hover{text-decoration:underline}
.sobrelinha{font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:500;
letter-spacing:.18em;text-transform:uppercase;color:var(--verde);margin:0 0 12px}
h1,h2,h3{font-family:Fraunces,Georgia,serif;letter-spacing:-.025em;text-wrap:balance}
h1{font-size:clamp(38px,6vw,64px);line-height:1.02;margin:0 0 14px;font-weight:900}
h1 em,h2 em{font-style:italic;color:var(--verde)}
.lede{font-size:19px;line-height:1.55;color:var(--suave);max-width:62ch;margin:0}
.livro-grade{display:grid;grid-template-columns:300px minmax(0,1fr);column-gap:52px;padding-block:34px 30px}
.trilho{grid-row:1/span 2}.livro-cabeca{grid-column:2}.livro-secoes{grid-column:2;min-width:0}
.trilho{position:sticky;top:26px;align-self:start}
.capa{margin:0}.capa img{display:block;width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;
border-radius:6px 14px 14px 6px;background:#e9dfc9;box-shadow:0 22px 38px -20px rgba(18,38,25,.55)}
.capa figcaption{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.1em;
text-transform:uppercase;color:var(--suave);margin-top:12px}
.ficha{margin:26px 0 0;border-top:2px solid var(--texto)}
.ficha div{display:grid;grid-template-columns:118px minmax(0,1fr);gap:12px;
padding:9px 0;border-bottom:1px solid var(--linha)}
.ficha dt{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.1em;
text-transform:uppercase;color:var(--suave);padding-top:3px}
.ficha dd{margin:0;font-size:15px;overflow-wrap:anywhere}
.autor-linha{font-size:19px;margin:0 0 6px}
.autor-linha a{font-weight:750;text-decoration:none}.autor-linha a:hover{text-decoration:underline}
.meta-linha{color:var(--suave);margin:0 0 20px}
.citacao{margin:0 0 24px;padding:2px 0 2px 20px;border-left:3px solid var(--verde);
font-family:Fraunces,Georgia,serif;font-style:italic;font-size:22px;line-height:1.35;max-width:34ch}
.acoes{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 14px}
.botao{display:inline-flex;align-items:center;justify-content:center;min-height:50px;
padding:12px 24px;border-radius:999px;font-weight:750;font-size:15.5px;text-decoration:none;
border:1.5px solid var(--verde);background:var(--verde);color:#fffdf7}
.botao:hover{background:var(--verde2)}
.botao.claro{background:transparent;color:var(--texto);border-color:rgba(23,33,26,.35)}
.botao.claro:hover{border-color:var(--verde);color:var(--verde)}
.nota-acoes{color:var(--suave);font-size:14.5px;margin:0 0 8px;max-width:58ch}
.secao{border-top:1px solid var(--linha);padding-block:30px 6px;max-width:74ch}
.secao h2{font-size:clamp(27px,3.6vw,36px);line-height:1.1;margin:0 0 16px;font-weight:800}
.secao h2 .num{font-family:"IBM Plex Mono",monospace;font-size:13px;font-weight:500;
letter-spacing:.14em;color:var(--verde);vertical-align:super;margin-right:10px}
.secao p{margin:0 0 16px;font-size:17px}
.secao ul{margin:0 0 16px;padding-left:22px}.secao li{margin-bottom:8px;font-size:17px}
.temas{display:grid;gap:0}
.tema{padding:16px 0;border-bottom:1px solid var(--linha)}
.tema:first-child{padding-top:2px}.tema:last-child{border-bottom:0}
.tema h3{font-size:21px;margin:0 0 6px}.tema p{margin:0;color:#33413a}
.personagens{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.personagem{background:var(--superficie);border:1px solid var(--linha);border-radius:14px;padding:18px}
.personagem h3{font-size:20px;margin:0 0 2px}
.personagem .papel{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.1em;
text-transform:uppercase;color:var(--verde);margin:0 0 10px}
.personagem p{margin:0;font-size:15.5px}
details{border-bottom:1px solid var(--linha);padding:6px 0}
summary{cursor:pointer;font-weight:750;font-size:17px;padding:12px 0;list-style-position:outside}
details p{margin:0 0 16px;color:#33413a}
.relacionados{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:16px;max-width:none}
.rel-card{display:flex;flex-direction:column;height:100%;box-sizing:border-box;text-decoration:none;color:var(--texto);background:var(--superficie);
border:1px solid var(--linha);border-radius:14px;padding:14px}
.rel-card:hover{border-color:var(--verde)}
.rel-card img{display:block;width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;
border-radius:4px 9px 9px 4px;background:#e9dfc9;margin-bottom:12px}
.rel-card strong{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.4em;font-family:Fraunces,Georgia,serif;font-size:18px;line-height:1.2}
.rel-card span{display:block;color:var(--suave);font-size:14px;margin-top:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-height:1.45em}
.lista-links{list-style:none;padding:0;margin:0}
.lista-links li{padding:10px 0;border-bottom:1px solid var(--linha);font-size:17px}
.lista-links li:last-child{border-bottom:0}
.lista-links span{color:var(--suave);font-size:15px}
.colecoes-linha{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.colecoes-linha a{display:inline-flex;align-items:center;min-height:42px;padding:8px 16px;
border:1.5px solid rgba(20,83,45,.4);border-radius:999px;text-decoration:none;font-weight:700;font-size:15px}
.colecoes-linha a:hover{background:var(--suave-verde)}
.pagina-texto{padding-block:44px 80px;max-width:780px}
.pagina-texto .secao{max-width:none}
.cartao-contato{background:var(--profundo);color:#fffdf7;border-radius:20px;padding:30px;margin:30px 0}
.cartao-contato p{color:rgba(255,253,247,.82);margin:0 0 14px;font-size:17px}
.cartao-contato a.email{color:#fffdf7;font-family:Fraunces,Georgia,serif;font-size:clamp(21px,4.4vw,30px);
font-weight:800;overflow-wrap:anywhere}
.revisao{font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.08em;
text-transform:uppercase;color:var(--suave);margin-top:34px}
footer{background:var(--profundo);color:#fffdf7;margin-top:70px}
.rodape{padding-block:38px 30px;display:grid;gap:20px}
.marca-rodape{font-family:Fraunces,Georgia,serif;font-size:30px;font-weight:900;letter-spacing:-.03em}
.marca-rodape em{font-style:italic;color:#a8dcb8}
footer nav{display:flex;flex-wrap:wrap;gap:6px 24px}
footer nav a{color:rgba(255,253,247,.8);text-decoration:none;font-weight:650;padding:6px 0}
footer nav a:hover{color:#fff;text-decoration:underline;text-underline-offset:5px}
.rodape p{color:rgba(255,253,247,.72);margin:0;max-width:70ch}
@media(max-width:820px){
  .livro-grade{grid-template-columns:1fr;gap:26px;padding-top:24px}
  .livro-cabeca{grid-column:1;order:1}
  .trilho{grid-column:1;grid-row:auto;order:2;position:static;max-width:230px}
  .livro-secoes{grid-column:1;order:3}
  .topo nav{margin-left:0}
  .envoltura{width:min(1180px,100% - 32px)}
  .cartao-contato{padding:24px 20px}
}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}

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

/* ===== Pagina de autor rica (2026-12-25): por onde comecar + linha do tempo ===== */
.comeco-grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin-top:18px}
.comeco-passo{background:var(--superficie);border:1px solid var(--linha);border-radius:16px;padding:20px;display:grid;gap:8px;align-content:start}
.comeco-passo.primeiro{border-color:var(--verde);box-shadow:inset 0 0 0 1px var(--verde)}
.comeco-rotulo{font-family:"IBM Plex Mono",monospace;font-size:11px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--verde);margin:0}
.comeco-passo h3{font-size:23px;line-height:1.15;margin:0}
.comeco-passo h3 a{text-decoration:none;color:var(--texto)}
.comeco-passo h3 a:hover{color:var(--verde);text-decoration:underline;text-underline-offset:4px}
.comeco-meta{color:var(--suave);font-size:14px;margin:0}
.comeco-porque{font-size:15.5px;line-height:1.55;margin:0}
.comeco-passo .botao{justify-self:start;margin-top:6px;min-height:44px;padding:10px 18px}
.linha-tempo{list-style:none;margin:22px 0 0;padding:0;position:relative}
.linha-tempo:before{content:"";position:absolute;left:74px;top:8px;bottom:8px;width:2px;background:var(--linha-forte)}
.linha-tempo li{position:relative;display:grid;grid-template-columns:58px 32px minmax(0,1fr);gap:0;align-items:baseline;padding:9px 0}
.linha-ano{font-family:"IBM Plex Mono",monospace;font-size:14px;font-weight:600;color:var(--verde);text-align:right;padding-right:2px}
.linha-ponto{justify-self:center;width:11px;height:11px;border-radius:50%;background:var(--fundo);border:3px solid var(--verde);transform:translateY(1px);position:relative;z-index:1}
.linha-obra{min-width:0}
.linha-obra a{font-family:Fraunces,Georgia,serif;font-size:19px;font-weight:700;color:var(--texto);text-decoration:none}
.linha-obra a:hover{color:var(--verde);text-decoration:underline;text-underline-offset:4px}
.linha-obra span{display:block;color:var(--suave);font-size:14px;margin-top:1px}
.linha-decada{font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--suave);margin:26px 0 4px 106px}
.linha-decada:first-of-type{margin-top:18px}
@media(max-width:560px){
.linha-tempo:before{left:52px}
.linha-tempo li{grid-template-columns:40px 24px minmax(0,1fr);padding:8px 0}
.linha-ano{font-size:12.5px}
.linha-obra a{font-size:17.5px}
.linha-decada{margin-left:76px}
}
""".strip()


def esc(v):
    return html.escape(str(v if v is not None else ""), quote=True)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s))
                   if unicodedata.category(c) != "Mn").lower()


def slug_autor(nome):
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", sem_acento(nome)))


def ano_texto(ano):
    try:
        a = int(ano)
    except (TypeError, ValueError):
        return str(ano or "")
    return f"{abs(a)} a.C." if a < 0 else str(a)


def tempo_texto(minutos):
    try:
        m = int(minutos)
    except (TypeError, ValueError):
        return ""
    if m < 60:
        return f"cerca de {m} min"
    h, r = divmod(m, 60)
    return f"cerca de {h}h" + (f"{r:02d}" if r else "")


def descricao_meta(texto, limite=158):
    t = re.sub(r"\s+", " ", str(texto or "")).strip()
    if len(t) <= limite:
        return t
    corte = t[:limite].rsplit(" ", 1)[0].rstrip(",;:—-")
    return corte + "…"


def paragrafos(texto):
    partes = [p.strip() for p in re.split(r"\n\s*\n", str(texto or "")) if p.strip()]
    return "\n".join(f"<p>{esc(p)}</p>" for p in partes)


def capa_de(livro):
    return livro.get("capa_externa_url") or livro.get("capa_url") or ""


_CACHE_TEMAS = {}


def relacionados(livro, catalogo, qtd=6):
    """Mesmo critério declarado na página do livro no site: mesmo autor
    primeiro, depois subgênero/gênero e temas parecidos (palavras-chave)."""
    def temas_de(x):
        if x["slug"] not in _CACHE_TEMAS:
            base = sem_acento(f"{x['titulo']} {x['autor']} {x.get('genero','')}")
            _CACHE_TEMAS[x["slug"]] = {
                sem_acento(t) for t in (x.get("palavras_chave") or [])
                if len(sem_acento(t)) > 3 and sem_acento(t) not in base}
        return _CACHE_TEMAS[x["slug"]]
    meus = temas_de(livro)
    pontuados = []
    for x in catalogo:
        if x["slug"] == livro["slug"]:
            continue
        pontos = 0
        if x["autor"] == livro["autor"]:
            pontos += 100
        if livro.get("subgenero") and x.get("subgenero") == livro["subgenero"]:
            pontos += 30
        elif livro.get("genero") and x.get("genero") == livro["genero"]:
            pontos += 20
        pontos += min(len(meus & temas_de(x)), 4) * 8
        if x.get("destaque"):
            pontos += 2
        if pontos > 0:
            pontuados.append((pontos, x))
    pontuados.sort(key=lambda p: (-p[0], p[1].get("ordem") or 9999))
    return [x for _, x in pontuados[:qtd]]


def cabecalho(titulo, descricao, canonical, og_tipo="website", og_imagem=None, json_ld=None):
    imagem = og_imagem or f"{BASE}/compartilhar.jpg"
    ld = ""
    if json_ld:
        ld = ('<script type="application/ld+json">'
              + json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")
              + "</script>\n")
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<script src="/assets/conta-cabeca.js?v=1"></script>
<script>try{{var t=localStorage.getItem("unlibrary-tema");if(t==="claro"||t==="escuro")document.documentElement.dataset.tema=t}}catch(e){{}}</script>
<meta name="google-site-verification" content="{META_VERIFICACAO}">
<meta name="google-adsense-account" content="{META_ADSENSE}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<link rel="canonical" href="{esc(canonical)}">
<meta name="robots" content="index, follow">
<link rel="icon" href="/favicon-v2.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32-v2.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon-v2.png">
<meta name="theme-color" content="#123524">
<meta property="og:type" content="{og_tipo}">
<meta property="og:site_name" content="UnLibrary">
<meta name="application-name" content="UnLibrary">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-title" content="UnLibrary">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(imagem)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(titulo)}">
<meta name="twitter:description" content="{esc(descricao)}">
<meta name="twitter:image" content="{esc(imagem)}">
{ld}<style>
{CSS}
</style>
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


def rodape(total, autores=None):
    return f"""
<footer>
  <div class="envoltura linha-rodape">
    <div class="rodape-org-marca">
      <span class="marca-rodape"><em>Un</em>Library</span>
      <p class="rodape-org-frase">Clássicos na grafia de hoje, para ler onde você estiver.</p>
      <p class="rodape-org-formatos">{total} livros{(" · " + str(autores) + " autores") if autores else ""}</p>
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
<script src="/assets/pagina-estatica.js" defer></script>
</body>
</html>
"""


def pagina_livro(livro, catalogo, colecoes_do_livro, total):
    slug = livro["slug"]
    url = f"{BASE}/livro/{slug}"
    titulo_pagina = f"{livro['titulo']} — {livro['autor']} | UnLibrary"
    descricao = descricao_meta(livro.get("sinopse"))
    autor_url = f"/autor/{slug_autor(livro['autor'])}"
    ano = ano_texto(livro.get("ano"))
    tempo = tempo_texto(livro.get("tempo_leitura_min"))

    livro_ld = {
        "@type": "Book",
        "name": livro["titulo"],
        "author": {"@type": "Person", "name": livro["autor"]},
        "genre": livro.get("genero") or None,
        "inLanguage": "pt-BR",
        "url": url,
        "image": f"{BASE}/og/{slug}.jpg",
        "description": descricao,
        "bookFormat": "https://schema.org/EBook",
        "isPartOf": {"@type": "WebSite", "name": "UnLibrary", "url": BASE + "/"},
        "publisher": {"@type": "Organization", "name": "UnLibrary", "url": BASE + "/"},
    }
    try:
        if int(livro.get("ano")) > 0:
            livro_ld["datePublished"] = str(int(livro["ano"]))
    except (TypeError, ValueError):
        pass
    livro_ld = {k: v for k, v in livro_ld.items() if v}
    grafo = [livro_ld, {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Acervo", "item": BASE + "/acervo"},
            {"@type": "ListItem", "position": 3, "name": livro["titulo"], "item": url},
        ],
    }]
    faq = [f for f in (livro.get("faq") or []) if isinstance(f, dict) and f.get("pergunta")]
    if faq:
        grafo.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["pergunta"],
                 "acceptedAnswer": {"@type": "Answer", "text": f.get("resposta", "")}}
                for f in faq],
        })
    json_ld = {"@context": "https://schema.org", "@graph": grafo}

    ficha_linhas = [
        ("Título", livro["titulo"]),
        ("Autor", livro["autor"]),
        ("Publicação original", ano),
        ("Gênero", livro.get("genero")),
        ("Tipo", livro.get("subgenero")),
        ("Nível de leitura", livro.get("nivel")),
        ("Idade sugerida", livro.get("idade")),
        ("Tempo de leitura", tempo),
        ("Edição UnLibrary", "Grafia atual, em EPUB e PDF"),
    ]
    ficha = "\n".join(
        f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>"
        for k, v in ficha_linhas if v)

    secoes = []
    n = 0

    def secao(titulo, corpo):
        nonlocal n
        n += 1
        return (f'<section class="secao"><h2><span class="num">{n:02d}</span>'
                f"{esc(titulo)}</h2>\n{corpo}\n</section>")

    if livro.get("indicado"):
        extra = ""
        detalhes = [x for x in [
            f"Leitura {str(livro['nivel']).lower()}" if livro.get("nivel") else "",
            str(livro.get("idade") or ""),
            f"Tempo estimado: {tempo}" if tempo else "",
        ] if x]
        if detalhes:
            extra = f"<p>{esc(' · '.join(detalhes))}.</p>"
        secoes.append(secao("Por que ler", f"<p>{esc(livro['indicado'])}</p>{extra}"))

    if livro.get("sinopse"):
        secoes.append(secao("Sobre a obra", paragrafos(livro["sinopse"])))

    temas = livro.get("temas") or []
    if temas:
        itens = []
        for t in temas:
            if isinstance(t, dict):
                itens.append(f'<div class="tema"><h3>{esc(t.get("titulo",""))}</h3>'
                             f"<p>{esc(t.get('texto',''))}</p></div>")
            else:
                itens.append(f'<div class="tema"><h3>{esc(t)}</h3></div>')
        secoes.append(secao("O que está em jogo",
                            '<div class="temas">' + "\n".join(itens) + "</div>"))

    personagens = livro.get("personagens") or []
    if personagens:
        cartoes = []
        for p in personagens:
            if isinstance(p, dict):
                papel = (f'<p class="papel">{esc(p["papel"])}</p>'
                         if p.get("papel") else "")
                texto = p.get("texto") or p.get("descricao") or ""
                cartoes.append(f'<article class="personagem"><h3>{esc(p.get("nome",""))}</h3>'
                               f"{papel}<p>{esc(texto)}</p></article>")
            else:
                cartoes.append(f'<article class="personagem"><h3>{esc(p)}</h3></article>')
        secoes.append(secao("Personagens",
                            '<div class="personagens">' + "\n".join(cartoes) + "</div>"))

    if faq:
        itens = "\n".join(
            f"<details><summary>{esc(f['pergunta'])}</summary>"
            f"<p>{esc(f.get('resposta',''))}</p></details>" for f in faq)
        secoes.append(secao("Perguntas frequentes", itens))

    if livro.get("autor_bio"):
        outros = [x for x in catalogo
                  if x["autor"] == livro["autor"] and x["slug"] != slug]
        outros.sort(key=lambda x: x.get("ordem") or 9999)
        corpo = paragrafos(livro["autor_bio"])
        corpo += (f'<p><a href="{autor_url}">Ver todos os livros de '
                  f"{esc(livro['autor'])} no acervo</a></p>")
        if outros:
            lista = "\n".join(
                f'<li><a href="/livro/{esc(x["slug"])}">{esc(x["titulo"])}</a> '
                f"<span>{esc(ano_texto(x.get('ano')))} · {esc(x.get('genero',''))}</span></li>"
                for x in outros[:8])
            corpo += (f"<h3>Outros livros de {esc(livro['autor'])} na casa</h3>"
                      f'<ul class="lista-links">{lista}</ul>')
        secoes.append(secao(f"Sobre {livro['autor']}", corpo))

    if colecoes_do_livro:
        links = "\n".join(
            f'<a href="/colecao/{esc(c["id"])}">{esc(c["titulo"])}</a>'
            for c in colecoes_do_livro)
        secoes.append(secao(
            "Nas coleções da casa",
            f"<p>{esc(livro['titulo'])} faz parte destas prateleiras montadas à mão:</p>"
            f'<div class="colecoes-linha">{links}</div>'
            '<p><a href="/colecoes">Ver todas as coleções</a> ou '
            '<a href="/paises">navegar pelos livros por país</a>.</p>'))
    else:
        secoes.append(secao(
            "Continue explorando",
            '<p><a href="/colecoes">Coleções da casa</a> · '
            '<a href="/paises">Livros por país</a> · '
            '<a href="/acervo">Acervo completo</a></p>'))

    rel = relacionados(livro, catalogo)
    if rel:
        cartoes = "\n".join(
            f'<a class="rel-card" href="/livro/{esc(x["slug"])}">'
            f'<img src="{esc(capa_de(x))}" alt="Capa de {esc(x["titulo"])}" '
            f'width="400" height="600" loading="lazy" decoding="async">'
            f"<strong>{esc(x['titulo'])}</strong>"
            f"<span>{esc(x['autor'])} · {esc(ano_texto(x.get('ano')))}</span></a>"
            for x in rel)
        secoes.append(
            '<section class="secao" style="max-width:none"><h2>'
            f'<span class="num">{n + 1:02d}</span>Leia também</h2>'
            "<p>Do mesmo autor, do mesmo gênero e de temas parecidos, "
            "escolhidos pelo catálogo da casa.</p>"
            f'<div class="relacionados">{cartoes}</div></section>')

    citacao = (f'<blockquote class="citacao">{esc(livro["citacao"])}</blockquote>'
               if livro.get("citacao") else "")
    genero_meta, subgenero_meta = livro.get("genero"), livro.get("subgenero")
    if genero_meta and subgenero_meta and genero_meta.lower() in subgenero_meta.lower():
        genero_meta = None  # "Romance · Romance classico" vira so o subgenero
    meta = " · ".join(x for x in [ano, genero_meta, subgenero_meta] if x)
    epub = livro.get("epub_url") or ""
    pdf = livro.get("pdf_url") or ""
    botoes_download = ""
    nome_arquivo = " - ".join(x for x in [livro.get("titulo"), livro.get("autor"), "UnLibrary"] if x)
    if epub:
        botoes_download += (f'<a class="botao claro" href="/api/baixar?livro={slug}&amp;formato=epub" '
                            f'download="{esc(nome_arquivo)}.epub">Baixar EPUB</a>')
    if pdf:
        botoes_download += (f'<a class="botao claro" href="/api/baixar?livro={slug}&amp;formato=pdf" '
                            f'download="{esc(nome_arquivo)}.pdf">Baixar PDF</a>')

    return (
        cabecalho(titulo_pagina, descricao, url, og_tipo="book",
                  og_imagem=f"{BASE}/og/{slug}.jpg", json_ld=json_ld)
        + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/acervo">Acervo</a> /
    <a href="{autor_url}">{esc(livro['autor'])}</a> / {esc(livro['titulo'])}
  </nav>
  <div class="livro-grade">
    <div class="trilho">
      <figure class="capa">
        <img src="{esc(capa_de(livro))}" alt="Capa de {esc(livro['titulo'])}, de {esc(livro['autor'])}"
             width="400" height="600" fetchpriority="high" decoding="async">
        <figcaption>Edição UnLibrary</figcaption>
      </figure>
      <dl class="ficha" aria-label="Ficha do livro">
{ficha}
      </dl>
    </div>
    <div class="livro-cabeca">
      <p class="sobrelinha">Ficha do acervo · {esc(livro.get('genero','Livro'))}</p>
      <h1>{esc(livro['titulo'])}</h1>
      <p class="autor-linha">de <a href="{autor_url}">{esc(livro['autor'])}</a></p>
      <p class="meta-linha">{esc(meta)}</p>
      {citacao}
      <div class="acoes">
        <a class="botao" href="/ler/{esc(slug)}">Ler agora</a>
        {botoes_download}
      </div>
      <p class="nota-acoes">Na página do livro, guarde na estante, avalie, comente e envie ao seu Kindle.</p>
    </div>
    <div class="livro-secoes">
{chr(10).join(secoes)}
    </div>
  </div>
</main>
"""
        + rodape(total))


def pagina_texto(slug_pagina, titulo, descricao, sobrelinha, h1, lede, secoes_html, total):
    url = f"{BASE}/{slug_pagina}"
    json_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": titulo, "url": url, "description": descricao,
         "inLanguage": "pt-BR",
         "isPartOf": {"@type": "WebSite", "name": "UnLibrary", "url": BASE + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": titulo.split(" | ")[0],
             "item": url}]},
    ]}
    return (
        cabecalho(titulo, descricao, url, json_ld=json_ld)
        + f"""
<main class="envoltura pagina-texto">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / {esc(titulo.split(' | ')[0])}
  </nav>
  <p class="sobrelinha" style="margin-top:26px">{esc(sobrelinha)}</p>
  <h1>{h1}</h1>
  <p class="lede">{lede}</p>
{secoes_html}
  <p class="revisao">Última revisão: {DATA_REVISAO}</p>
</main>
"""
        + rodape(total))


def secoes_texto(pares):
    saida = []
    for i, (titulo, corpo) in enumerate(pares, 1):
        saida.append(f'<section class="secao"><h2><span class="num">{i:02d}</span>'
                     f"{esc(titulo)}</h2>\n{corpo}\n</section>")
    return "\n".join(saida)


def paginas_institucionais(catalogo, descobertas):
    total = len(catalogo)
    autores = len({l["autor"] for l in catalogo})
    colecoes = descobertas.get("colecoes") or []
    nomes_colecoes = ", ".join(c["titulo"].lower() for c in colecoes)

    sobre = pagina_texto(
        "sobre",
        "Sobre a UnLibrary | Clássicos com a ortografia de hoje",
        f"A UnLibrary reúne {total} clássicos de {autores} autores com a ortografia "
        "atualizada, pra ler no navegador, baixar em EPUB e PDF ou enviar ao Kindle.",
        "Sobre",
        "Clássicos com a grafia <em>de hoje</em>.",
        f"A UnLibrary junta {total} livros de {autores} autores — Machado de Assis, "
        "Eça de Queiroz, Camões, Poe, Grimm, Lobato e companhia — com a ortografia "
        "atualizada, pra você ler a história sem tropeçar na grafia de outro século.",
        secoes_texto([
            ("O que tem aqui",
             "<p>Cada livro tem página própria com sinopse, temas, personagens, perguntas "
             "frequentes, tempo estimado de leitura e apresentação do autor, antes de você "
             "baixar qualquer coisa. Dá pra ler aqui no navegador, capítulo por capítulo; "
             "baixar em EPUB, pra Kindle e leitores digitais; ou em PDF, pra ler na tela ou "
             "imprimir.</p>"
             "<p>Com conta gratuita, você guarda livros na estante, marca o que quer ler, "
             "está lendo ou já leu, continua de onde parou em outro aparelho, monta listas "
             "de leitura, avalia e comenta os livros, pede um clássico que ainda não está "
             "na casa e envia o EPUB direto pro seu Kindle.</p>"),
            ("Como a ortografia é atualizada",
             "<p>Sem rodeio: a modernização é sistemática e automatizada, com revisão por "
             "amostragem do resultado. Não é uma releitura humana palavra por palavra de "
             "cada livro, e a gente não finge que é. O que muda é a grafia — acento, letra "
             "dobrada, pontuação de época. A história, as frases e o vocabulário do autor "
             "ficam como ele escreveu.</p>"
             "<p>Se você encontrar um erro de grafia ou um trecho estranho numa edição, "
             "a revisão da casa corrige: é assim que ela melhora, livro por livro.</p>"),
            ("De onde os livros vêm",
             "<p>São obras clássicas, de autores que já não estão entre nós há muito tempo, "
             f"reunidas numa edição só da casa: mesma cara, mesma grafia atual e mesmo "
             f"cuidado de apresentação em todos os {total}. A busca enxerga só os livros da "
             "coleção — o que aparece aqui, você pode abrir e ler.</p>"),
            ("Por onde começar",
             f'<p>Se a lista inteira assusta, começa pelas <a href="/colecoes">coleções '
             f"da casa</a> ({esc(nomes_colecoes)}): recortes montados à mão, cada um dizendo "
             'o critério dele. Ou abre o <a href="/acervo">acervo</a> e filtra por gênero, '
             "autor ou época — a busca também acha livro por trecho conhecido, tipo "
             "“olhos de ressaca”, e perdoa erro de digitação no nome do autor.</p>"
             '<p>Também dá pra navegar <a href="/paises">pelos países dos autores</a> e '
             "chegar em cada livro pela página do autor dele.</p>"),
            ("As regras da casa",
             '<p>As regras do site estão nos <a href="/termos">termos de uso</a> e o '
             'que a gente guarda de dados, na <a href="/privacidade">política de '
             'privacidade</a>. Pedido de clássico que ainda não está no acervo é pela '
             'página de <a href="/pedidos">pedidos</a>, com conta.</p>'),
        ]), total)


    privacidade = pagina_texto(
        "privacidade",
        "Política de privacidade | UnLibrary",
        "O que a UnLibrary guarda de verdade: conta, estante, progresso de leitura, "
        "comentários, dados no seu navegador e os serviços que processam isso.",
        "Privacidade",
        "O que a gente guarda, <em>sem letra miúda</em>.",
        "Esta página conta, em português claro, quais dados a UnLibrary guarda, "
        "pra quê, onde eles ficam e como você pede pra ver, corrigir ou apagar tudo.",
        secoes_texto([
            ("Ler sem conta",
             "<p>Você pode navegar pelo acervo, abrir as páginas dos livros, ler no "
             "navegador e baixar EPUB e PDF sem criar conta. Nesse uso, a gente não pede "
             "seu nome nem seu email.</p>"
             "<p>Pra saber quais livros são mais abertos e baixados, o site registra "
             "eventos anônimos de uso por livro — abertura da página, download, envio ao "
             "Kindle e livro guardado na estante. Esse registro guarda só o livro e o tipo "
             "de evento, sem identificar quem fez.</p>"),
            ("O que fica no seu navegador",
             "<p>O site usa o armazenamento local do navegador (localStorage e "
             "sessionStorage) pra funcionar direito no seu aparelho. Fica guardado aí:</p>"
             "<ul>"
             "<li>sua estante e os estados de leitura (quero ler, lendo, lido);</li>"
             "<li>seu progresso no leitor do navegador e suas preferências de leitura "
             "(tamanho da letra e tema claro ou escuro);</li>"
             "<li>uma cópia do catálogo, pra página abrir rápido;</li>"
             "<li>sua sessão, quando você entra na conta, e avisos que você já viu.</li>"
             "</ul>"
             "<p>Isso fica no seu aparelho: limpar os dados do site no navegador apaga "
             "essa parte. A UnLibrary não usa cookies próprios de rastreamento nem de "
             "publicidade. As fontes do site são carregadas do Google Fonts e algumas "
             "capas vêm da Open Library; ao carregar esses arquivos, seu navegador se "
             "conecta a esses serviços, como acontece em qualquer site.</p>"),
            ("Com conta",
             "<p>A conta é gratuita e serve pra sincronizar sua leitura entre aparelhos e "
             "enviar livros ao Kindle. Com conta, a gente guarda:</p>"
             "<ul>"
             "<li><strong>dados de acesso:</strong> seu email, seu nome (se você informar) "
             "e sua senha em forma protegida pelo serviço de autenticação — a gente não "
             "vê nem guarda sua senha em texto aberto;</li>"
             "<li><strong>perfil:</strong> o email do seu Kindle, se você cadastrar;</li>"
             "<li><strong>sua leitura:</strong> estante, estados de leitura e progresso no "
             "leitor, sincronizados com a conta;</li>"
             "<li><strong>o que você publica:</strong> avaliações, comentários (com seu "
             "nome, o texto e a data — comentários são públicos na página do livro), "
             "listas de leitura e pedidos de livros com seus votos;</li>"
             "<li><strong>histórico de envios ao Kindle:</strong> qual livro foi enviado, "
             "quando e se deu certo.</li>"
             "</ul>"
             "<p>A gente usa esses dados só pra fazer o site funcionar pra você: entrar na "
             "conta, mostrar sua estante, continuar sua leitura, enviar o livro ao seu "
             "Kindle e exibir o que você publicou. Não vendemos seus dados.</p>"),
            ("Quem processa esses dados",
             "<p>Dois serviços sustentam a casa e processam dados em nosso nome:</p>"
             "<ul>"
             "<li><strong>Supabase</strong> — banco de dados e autenticação: é onde ficam "
             "conta, perfil, estante, progresso, comentários, listas, pedidos e o "
             "histórico de envios;</li>"
             "<li><strong>Vercel</strong> — hospedagem do site: entrega as páginas e "
             "arquivos e mantém registros técnicos de acesso, como qualquer hospedagem.</li>"
             "</ul>"
             "<p>Os emails de confirmação de conta e de envio ao Kindle saem pelo serviço "
             "de email da casa. Quando você envia um livro ao Kindle, o arquivo vai pro "
             "email do seu aparelho e passa pelos sistemas da Amazon, pelas regras dela.</p>"),
            ("Seus direitos e como exercer",
             "<p>Você pode pedir, a qualquer momento, pra ver os dados que a gente guarda "
             "sobre você, corrigir o que estiver errado, exportar o que for seu ou excluir "
             "sua conta e seus dados. Comentário seu você mesmo apaga na página do livro "
             "e os dados da sua conta você apaga na própria conta. " 
             "A gente confirma que o pedido veio de você e faz a exclusão dos dados da "
             "conta — incluindo perfil, estante, progresso, avaliações, comentários, "
             "listas, pedidos e histórico de envios.</p>"
             "<p>Dados que ficam só no seu navegador você apaga limpando os dados do site "
             "nas configurações do navegador.</p>"),
            ("Mudanças nesta política",
             "<p>Se o site passar a guardar algo novo ou usar um serviço novo, esta página "
             "é atualizada e a data de revisão muda. Vale a versão que estiver publicada "
             "aqui.</p>"),
        ]), total)

    termos = pagina_texto(
        "termos",
        "Termos de uso | UnLibrary",
        "As regras da UnLibrary: clássicos com ortografia atualizada pra leitura "
        "pessoal, conta, comentários, listas, pedidos e envio ao Kindle.",
        "Termos de uso",
        "As regras <em>da casa</em>.",
        "Usar a UnLibrary é simples e gratuito. Estes termos contam o que você pode "
        "esperar do site e o que a gente espera de quem lê aqui.",
        secoes_texto([
            ("O que a UnLibrary é",
             f"<p>A UnLibrary é uma biblioteca digital de {total} obras clássicas, em "
             "edições da casa com a ortografia atualizada. Cada livro pode ser lido no "
             "navegador ou baixado em EPUB e PDF; com conta gratuita, também dá pra "
             "guardar na estante, montar listas, avaliar, comentar, pedir livros e enviar "
             "o EPUB direto ao seu Kindle.</p>"),
            ("Sobre as edições",
             "<p>A atualização da ortografia é sistemática e automatizada, com revisão por "
             "amostragem — não é uma releitura humana palavra por palavra. A gente trabalha "
             "pra edição sair fiel e limpa, mas não promete perfeição: um erro de grafia ou "
             "de formatação pode escapar. Achou um? "
             'A revisão da casa corrige, edição por edição.</p>'
             "<p>Sinopses, temas, personagens, perguntas frequentes e apresentações de "
             "autor são textos de apresentação da casa, feitos pra ajudar você a escolher "
             "e entender a obra — não substituem a leitura do livro.</p>"),
            ("Uso pessoal",
             "<p>Os arquivos são pra sua leitura pessoal: baixar, guardar nos seus "
             "aparelhos e enviar pro seu Kindle, à vontade. Não use o site pra revender as "
             "edições da casa como se fossem suas, nem pra sobrecarregar o serviço com "
             "acessos automatizados em massa, tentar entrar na conta de outra pessoa ou "
             "atrapalhar o uso de quem está lendo.</p>"),
            ("Sua conta",
             "<p>Você é responsável por manter sua senha guardada e pelo que acontece na "
             "sua conta. O email do Kindle que você cadastra precisa ser o do seu "
             "aparelho, e o envio depende de o remetente da casa estar aprovado na sua "
             "conta Amazon. Se algo sair errado — livro que não chegou, conta que você não "
             "reconhece — troque a senha em Minha conta e confira os aparelhos "
             "conectados.</p>"),
            ("Comentários, listas e pedidos",
             "<p>Comentário é pra falar do livro: conta o que achou, sem entregar o final "
             "pra quem ainda vai ler. Não vale spam, propaganda, ofensa a outras pessoas, "
             "discurso de ódio nem publicar dados pessoais de terceiros. Listas e pedidos "
             "seguem o mesmo espírito: são sobre livros.</p>"
             "<p>A gente pode remover comentário, lista ou pedido que quebre essas regras "
             "e, em caso de abuso repetido, encerrar a conta. Você pode apagar seus "
             "próprios comentários quando quiser, na página do livro.</p>"),
            ("Disponibilidade",
             "<p>O acervo pode mudar: livros entram, edições são corrigidas e, se algo "
             "precisar sair, sai. O site pode ficar fora do ar por manutenção ou problema "
             "nos serviços que o sustentam. A gente não promete disponibilidade "
             "ininterrupta nem prazo de entrega no Kindle, porque parte do caminho — sua "
             "internet, sua conta Amazon, seu aparelho — não está nas nossas mãos.</p>"),
            ("Direitos sobre as obras",
             "<p>As obras do acervo são clássicos de autores mortos há muito tempo, "
             "reunidos em edição da casa. Se você detém direitos sobre alguma obra, capa ou "
             "texto presente no site e entende que algo está incorreto, o caso é "
             "examinado pela casa e a edição é corrigida ou retirada.</p>"),
            ("Mudanças nestes termos",
             "<p>Se as regras mudarem, esta página é atualizada e a data de revisão muda. "
             "Continuar usando o site depois da mudança significa aceitar a versão nova. "
             'O que a gente guarda de dados está na <a href="/privacidade">política '
             "de privacidade</a>.</p>"),
        ]), total)

    return {"sobre": sobre,
            "privacidade": privacidade, "termos": termos}


def cartoes_livros(livros):
    return "\n".join(
        f'<a class="rel-card" href="/livro/{esc(x["slug"])}">'
        f'<img src="{esc(capa_de(x))}" alt="Capa de {esc(x["titulo"])}" '
        f'width="400" height="600" loading="lazy" decoding="async">'
        f"<strong>{esc(x['titulo'])}</strong>"
        f"<span>{esc(x['autor'])} · {esc(ano_texto(x.get('ano')))}</span></a>"
        for x in livros)



def _pontos_comeco(livro):
    pontos = 0
    if livro.get("destaque"):
        pontos += 60
    nivel = sem_acento(livro.get("nivel") or "")
    if "facil" in nivel or "iniciante" in nivel:
        pontos += 25
    elif "medio" in nivel:
        pontos += 12
    tempo = livro.get("tempo_leitura_min") or 9999
    if tempo <= 90:
        pontos += 20
    elif tempo <= 240:
        pontos += 12
    elif tempo <= 420:
        pontos += 5
    ordem = livro.get("ordem") or 9999
    pontos += max(0, 20 - min(ordem, 200) // 10)
    if livro.get("indicado"):
        pontos += 5
    return pontos


def caminho_comeco(nome, livros):
    """Por onde comecar: porta de entrada, segundo passo e obra de folego,
    escolhidos so com dados reais do catalogo (destaque, nivel, tempo,
    ordem da casa e o campo indicado de cada livro)."""
    if not livros:
        return ""
    ordenados = sorted(livros, key=lambda x: (-_pontos_comeco(x), x.get("ordem") or 9999, x["titulo"]))
    passos = []
    primeiro = ordenados[0]
    passos.append(("Comece por este", primeiro,
                   primeiro.get("indicado") or
                   "É a porta de entrada que a casa indica pra conhecer " + nome + "."))
    restantes = [x for x in ordenados[1:]]
    if restantes:
        # segundo passo: leitura curta de verdade, a melhor pontuada entre as curtas
        curtos = [x for x in restantes if (x.get("tempo_leitura_min") or 9999) <= 120]
        segundo = (max(curtos, key=lambda x: (_pontos_comeco(x), -(x.get("tempo_leitura_min") or 9999)))
                   if curtos else min(restantes, key=lambda x: x.get("tempo_leitura_min") or 9999))
        passos.append(("Depois, sem pressa", segundo,
                       segundo.get("indicado") or
                       "Continua o caminho sem exigir fôlego de romance longo."))
        restantes = [x for x in restantes if x["slug"] != segundo["slug"]]
    if restantes:
        # terceiro: obra madura/tardia de destaque, ou a mais tardia do acervo
        tardios = [x for x in restantes if isinstance(x.get("ano"), int)]
        terceiro = max(tardios, key=lambda x: (bool(x.get("destaque")), x["ano"])) if tardios else restantes[0]
        ano = ano_texto(terceiro.get("ano"))
        passos.append(("Quando já estiver dentro", terceiro,
                       (terceiro.get("indicado") or
                        "Pra ler com o autor já conhecido.") +
                       (f" É de {ano}, já na fase madura do que a casa tem dele." if ano else "")))
    cartoes = []
    for i, (rotulo, livro, porque) in enumerate(passos):
        meta = " · ".join(x for x in [ano_texto(livro.get("ano")), livro.get("genero") or "",
                                       tempo_texto(livro.get("tempo_leitura_min"))] if x)
        cartoes.append(
            f'<article class="comeco-passo{" primeiro" if i == 0 else ""}">'
            f'<p class="comeco-rotulo">{esc(rotulo)}</p>'
            f'<h3><a href="/livro/{esc(livro["slug"])}">{esc(livro["titulo"])}</a></h3>'
            f'<p class="comeco-meta">{esc(meta)}</p>'
            f'<p class="comeco-porque">{esc(porque)}</p>'
            f'<a class="botao{" claro" if i else ""}" href="/livro/{esc(livro["slug"])}">'
            f'{"Ler este primeiro" if i == 0 else "Ver o livro"}</a></article>')
    intro = ("Um livro só no acervo, e é por ele mesmo: " if len(livros) == 1 else
             "Não precisa encarar a obra inteira de uma vez. Este é o caminho "
             "que a casa recomenda, do primeiro passo à fase madura: ")
    return (f'<p>{esc(intro)}</p><div class="comeco-grade">{"".join(cartoes)}</div>')


def linha_do_tempo(livros):
    """Linha do tempo verdadeira: so obras do acervo, agrupadas por decada
    quando a obra atravessa tempo suficiente pra isso fazer sentido."""
    com_ano = [x for x in livros if isinstance(x.get("ano"), int)]
    sem_ano = [x for x in livros if not isinstance(x.get("ano"), int)]
    amplitude = (max(x["ano"] for x in com_ano) - min(x["ano"] for x in com_ano)) if len(com_ano) > 1 else 0
    agrupar = amplitude >= 25 and len(com_ano) >= 6
    partes = []
    decada_atual = None
    itens = []
    def fechar():
        if itens:
            partes.append(f'<ol class="linha-tempo">{"".join(itens)}</ol>')
            itens.clear()
    for x in com_ano:
        if agrupar:
            decada = (x["ano"] // 10) * 10
            if decada != decada_atual:
                fechar()
                decada_atual = decada
                rotulo = f"Anos {decada}" if decada >= 1000 else ano_texto(decada)
                partes.append(f'<p class="linha-decada">{esc(rotulo)}</p>')
        meta = " · ".join(v for v in [x.get("genero") or "",
                                       tempo_texto(x.get("tempo_leitura_min"))] if v)
        itens.append(
            f'<li><span class="linha-ano">{esc(ano_texto(x["ano"]))}</span>'
            f'<span class="linha-ponto" aria-hidden="true"></span>'
            f'<span class="linha-obra"><a href="/livro/{esc(x["slug"])}">{esc(x["titulo"])}</a>'
            f'<span>{esc(meta)}</span></span></li>')
    fechar()
    for x in sem_ano:
        meta = " · ".join(v for v in [x.get("genero") or "",
                                       tempo_texto(x.get("tempo_leitura_min"))] if v)
        partes.append(
            f'<ol class="linha-tempo"><li><span class="linha-ano">s/d</span>'
            f'<span class="linha-ponto" aria-hidden="true"></span>'
            f'<span class="linha-obra"><a href="/livro/{esc(x["slug"])}">{esc(x["titulo"])}</a>'
            f'<span>{esc(meta)}</span></span></li></ol>')
    return "".join(partes)


def pagina_autor(nome, livros, pais, total, autores=None):
    slug = slug_autor(nome)
    url = f"{BASE}/autor/{slug}"
    livros = sorted(livros, key=lambda x: (x.get("ano") if isinstance(x.get("ano"), int) else 9999,
                                           x["titulo"]))
    bio = max((l.get("autor_bio") or "" for l in livros), key=len)
    anos = [l["ano"] for l in livros if isinstance(l.get("ano"), int)]
    generos = []
    for l in livros:
        if l.get("genero") and l["genero"] not in generos:
            generos.append(l["genero"])
    descricao = descricao_meta(
        bio or f"{len(livros)} livro(s) de {nome} na UnLibrary, com ortografia atualizada.")
    json_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Person", "name": nome, "url": url, "description": descricao},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Autores", "item": BASE + "/paises"},
            {"@type": "ListItem", "position": 3, "name": nome, "item": url}]}]}
    meta = " · ".join(x for x in [
        pais or "",
        f"{len(livros)} {'livro' if len(livros) == 1 else 'livros'} no acervo",
        (f"de {ano_texto(min(anos))} a {ano_texto(max(anos))}" if anos else ""),
        " · ".join(generos[:4])] if x)
    lista = "\n".join(
        f'<li><a href="/livro/{esc(x["slug"])}">{esc(x["titulo"])}</a> '
        f"<span>{esc(ano_texto(x.get('ano')))} · {esc(x.get('genero',''))}</span></li>"
        for x in livros)
    return (
        cabecalho(f"{nome} | UnLibrary", descricao, url, json_ld=json_ld)
        + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/acervo">Acervo</a> / Autor / {esc(nome)}
  </nav>
  <div style="padding-block:34px 10px;max-width:78ch">
    <p class="sobrelinha">Autor no acervo{(' · ' + esc(pais)) if pais else ''}</p>
    <h1>{esc(nome)}</h1>
    <p class="meta-linha">{esc(meta)}</p>
    <div class="acoes">
      <a class="botao" href="/autor/{esc(slug)}">Abrir no site</a>
      <a class="botao claro" href="/acervo">Explorar o acervo</a>
    </div>
  </div>
  <section class="secao"><h2><span class="num">01</span>Quem foi</h2>
{paragrafos(bio) if bio else '<p>Os livros abaixo são o que a casa tem deste autor.</p>'}
  </section>
  <section class="secao" style="max-width:none"><h2><span class="num">02</span>Por onde começar</h2>
    {caminho_comeco(nome, livros)}
  </section>
  <section class="secao"><h2><span class="num">03</span>Linha do tempo da obra</h2>
    <p>As obras de {esc(nome)} que estão no acervo, na ordem em que foram publicadas.</p>
    {linha_do_tempo(livros)}
    <p style="margin-top:22px"><a href="/colecoes">Coleções da casa</a> · <a href="/paises">Livros por país</a></p>
  </section>
  <section class="secao" style="max-width:none"><h2><span class="num">04</span>Na estante da casa</h2>
    <div class="relacionados">{cartoes_livros(livros)}</div>
  </section>
</main>
"""
        + rodape(total, autores))


def pagina_colecao(colecao, catalogo, total):
    por_slug = {l["slug"]: l for l in catalogo}
    livros = [por_slug[s] for s in (colecao.get("livros") or []) if s in por_slug]
    url = f"{BASE}/colecao/{colecao['id']}"
    descricao = descricao_meta(colecao.get("descricao"))
    json_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": colecao["titulo"], "url": url,
         "description": descricao, "inLanguage": "pt-BR"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Coleções", "item": BASE + "/colecoes"},
            {"@type": "ListItem", "position": 3, "name": colecao["titulo"], "item": url}]}]}
    lista = "\n".join(
        f'<li><a href="/livro/{esc(x["slug"])}">{esc(x["titulo"])}</a> '
        f"<span>{esc(x['autor'])} · {esc(ano_texto(x.get('ano')))}</span></li>"
        for x in livros)
    return (
        cabecalho(f"{colecao['titulo']} — coleção | UnLibrary", descricao, url, json_ld=json_ld)
        + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/colecoes">Coleções</a> / {esc(colecao['titulo'])}
  </nav>
  <div style="padding-block:34px 10px;max-width:78ch">
    <p class="sobrelinha">Coleção da casa · {len(livros)} livros</p>
    <h1>{esc(colecao['titulo'])}</h1>
    <p class="lede">{esc(colecao.get('descricao',''))}</p>
    <p style="margin-top:18px"><strong>Como entrou:</strong> {esc(colecao.get('criterio',''))}</p>
    <div class="acoes">
      <a class="botao" href="/colecao/{esc(colecao['id'])}">Abrir no site</a>
      <a class="botao claro" href="/colecoes">Todas as coleções</a>
    </div>
  </div>
  <section class="secao" style="max-width:none"><h2><span class="num">01</span>Os livros da prateleira</h2>
    <div class="relacionados">{cartoes_livros(livros)}</div>
  </section>
  <section class="secao"><h2><span class="num">02</span>Lista completa</h2>
    <ul class="lista-links">{lista}</ul>
  </section>
</main>
"""
        + rodape(total))


def pagina_colecoes(colecoes, catalogo, total):
    url = f"{BASE}/colecoes"
    descricao = ("Nove prateleiras montadas à mão na UnLibrary: pra começar, Machado "
                 "completo, terror clássico e três recortes por época, de antes de 1800 "
                 "ao século 20. Cada coleção diz o critério dela.")
    blocos = []
    for c in colecoes:
        blocos.append(
            f'<div class="tema"><h3><a href="/colecao/{esc(c["id"])}">{esc(c["titulo"])}</a></h3>'
            f"<p>{esc(c.get('descricao',''))}</p>"
            f'<p style="margin-top:8px;color:var(--suave)">{len(c.get("livros") or [])} livros · '
            f"{esc(c.get('criterio',''))}</p></div>")
    return (
        cabecalho("Coleções da casa | UnLibrary", descricao, url)
        + f"""
<main class="envoltura pagina-texto">
  <nav class="migalha" aria-label="Você está aqui"><a href="/">Início</a> / Coleções</nav>
  <p class="sobrelinha" style="margin-top:26px">Coleções</p>
  <h1>Prateleiras <em>montadas à mão</em>.</h1>
  <p class="lede">Nove recortes do acervo pra você não precisar encarar os {total} livros
  de uma vez. Cada coleção diz o critério dela, sem número inventado.</p>
  <section class="secao"><div class="temas">{''.join(blocos)}</div>
  <p style="margin-top:20px">Quer outro recorte? <a href="/paises">Vê os livros por país</a>
  ou <a href="/acervo">filtra o acervo do seu jeito</a>.</p></section>
</main>
"""
        + rodape(total))


def pagina_paises(catalogo, descobertas, total):
    url = f"{BASE}/paises"
    pais_por_autor = descobertas.get("pais_por_autor") or {}
    por_pais = {}
    sem_pais = []
    for l in catalogo:
        pais = pais_por_autor.get(l["autor"])
        if pais:
            por_pais.setdefault(pais, []).append(l)
        else:
            sem_pais.append(l)
    ordenados = sorted(por_pais.items(), key=lambda kv: -len(kv[1]))
    descricao = (f"Os {total} clássicos da UnLibrary organizados pelo país de origem "
                 f"do autor, em {len(ordenados)} países, com autor sem país confirmado "
                 "declarado à parte.")
    blocos = []
    for pais, livros in ordenados:
        autores = sorted({l["autor"] for l in livros})
        links_autores = " · ".join(
            f'<a href="/autor/{slug_autor(a)}.html">{esc(a)}</a>' for a in autores)
        lista = "\n".join(
            f'<li><a href="/livro/{esc(x["slug"])}">{esc(x["titulo"])}</a> '
            f"<span>{esc(x['autor'])} · {esc(ano_texto(x.get('ano')))}</span></li>"
            for x in sorted(livros, key=lambda x: x["titulo"]))
        blocos.append(
            f'<section class="secao"><h2>{esc(pais)}</h2>'
            f"<p>{len(livros)} {'livro' if len(livros)==1 else 'livros'} · "
            f"{len(autores)} {'autor' if len(autores)==1 else 'autores'}: {links_autores}</p>"
            f'<ul class="lista-links">{lista}</ul></section>')
    if sem_pais:
        autores = sorted({l["autor"] for l in sem_pais})
        links_autores = " · ".join(
            f'<a href="/autor/{slug_autor(a)}.html">{esc(a)}</a>' for a in autores)
        blocos.append(
            '<section class="secao"><h2>Sem país confirmado</h2>'
            f"<p>{esc(descobertas.get('metodo_paises',''))}</p>"
            f"<p>{len(sem_pais)} livros de: {links_autores}</p></section>")
    return (
        cabecalho("Livros por país | UnLibrary", descricao, url)
        + f"""
<main class="envoltura pagina-texto">
  <nav class="migalha" aria-label="Você está aqui"><a href="/">Início</a> / Países</nav>
  <p class="sobrelinha" style="margin-top:26px">Mapa dos livros</p>
  <h1>De onde vem <em>cada clássico</em>.</h1>
  <p class="lede">{total - len(sem_pais)} dos {total} livros têm país confirmado, em
  {len(ordenados)} países. País é a nacionalidade ou origem mais conhecida do autor;
  quem não tem confirmação fica declarado à parte, sem chute.</p>
{''.join(blocos)}
</main>
"""
        + rodape(total))


def garantir_metas_404_e_robots(site):
    """404 também nasce com as duas metas; robots sempre aponta pro sitemap."""
    caminho404 = site / "404.html"
    if caminho404.exists():
        texto = caminho404.read_text(encoding="utf-8")
        faltam = ""
        if "google-site-verification" not in texto:
            faltam += f'<meta name="google-site-verification" content="{META_VERIFICACAO}">\n'
        if "google-adsense-account" not in texto:
            faltam += f'<meta name="google-adsense-account" content="{META_ADSENSE}">\n'
        if faltam:
            texto = texto.replace('<meta charset="utf-8">',
                                  '<meta charset="utf-8">\n' + faltam.rstrip(), 1)
            caminho404.write_text(texto, encoding="utf-8")
    robots = site / "robots.txt"
    conteudo = robots.read_text(encoding="utf-8") if robots.exists() else "User-agent: *\nAllow: /\n"
    if "Sitemap:" not in conteudo:
        conteudo = conteudo.rstrip() + f"\n\nSitemap: {BASE}/sitemap.xml\n"
        robots.write_text(conteudo, encoding="utf-8")


def atualizar_sitemap(caminho, urls_novas):
    """Estende o sitemap sem remover nada: mantém todas as URLs que já
    estavam (inclusive as da frente do Search Console) e acrescenta as
    que faltarem, com lastmod nas páginas geradas por este script."""
    texto = caminho.read_text(encoding="utf-8") if caminho.exists() else ""
    # rotas que sairam do app nao voltam pro sitemap (clube, 2026-12-22)
    removidas = {BASE + "/clube"}
    def limpa(u):
        u = u.replace(BASE + "/#/", BASE + "/")
        if u.endswith(".html"):
            u = u[:-5]
        return u
    existentes = []
    for u in re.findall(r"<loc>([^<]+)</loc>", texto):
        u = limpa(u)
        if u not in removidas and u not in existentes:
            existentes.append(u)
    urls_novas = [u for u in urls_novas if u not in removidas]
    vistos = set(existentes)
    linhas = []
    for loc in existentes:
        if loc in urls_novas:
            linhas.append(f"<url><loc>{loc}</loc><lastmod>{LASTMOD}</lastmod></url>")
        else:
            # preserva a entrada original inteira (com lastmod se tinha)
            m = re.search(r"<url><loc>" + re.escape(loc) + r"</loc>.*?</url>", texto)
            linhas.append(m.group(0) if m else f"<url><loc>{loc}</loc></url>")
    for loc in urls_novas:
        if loc not in vistos:
            linhas.append(f"<url><loc>{loc}</loc><lastmod>{LASTMOD}</lastmod></url>")
    saida = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             + "\n".join(linhas) + "\n</urlset>\n")
    caminho.write_text(saida, encoding="utf-8")
    return len(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=str(Path(__file__).resolve().parent.parent))
    args = ap.parse_args()
    raiz = Path(args.raiz)
    site = raiz / "site"
    catalogo = json.loads((site / "catalogo.json").read_text(encoding="utf-8"))
    for _l in catalogo:  # capitalização consistente de gênero/subgênero
        for _campo in ("genero", "subgenero"):
            _v = str(_l.get(_campo) or "").strip()
            if _v: _l[_campo] = _v[:1].upper() + _v[1:]
    descobertas = json.loads((site / "descobertas.json").read_text(encoding="utf-8"))
    colecoes = descobertas.get("colecoes") or []
    total = len(catalogo)

    (site / "livro").mkdir(parents=True, exist_ok=True)
    urls = []
    tamanhos = []
    for livro in catalogo:
        do_livro = [c for c in colecoes if livro["slug"] in (c.get("livros") or [])]
        pagina = pagina_livro(livro, catalogo, do_livro, total)
        destino = site / "livro" / f"{livro['slug']}.html"
        destino.write_text(pagina, encoding="utf-8")
        tamanhos.append(len(pagina.encode("utf-8")))
        urls.append(f"{BASE}/livro/{livro['slug']}")

    institucionais = paginas_institucionais(catalogo, descobertas)
    for nome, pagina in institucionais.items():
        (site / f"{nome}.html").write_text(pagina, encoding="utf-8")
        urls.append(f"{BASE}/{nome}")

    pais_por_autor = descobertas.get("pais_por_autor") or {}
    por_autor = {}
    for livro in catalogo:
        por_autor.setdefault(livro["autor"], []).append(livro)
    (site / "autor").mkdir(parents=True, exist_ok=True)
    for nome, livros in por_autor.items():
        slug = slug_autor(nome)
        (site / "autor" / f"{slug}.html").write_text(
            pagina_autor(nome, livros, pais_por_autor.get(nome), total, len(por_autor)), encoding="utf-8")
        urls.append(f"{BASE}/autor/{slug}")
    (site / "colecao").mkdir(parents=True, exist_ok=True)
    for colecao in colecoes:
        (site / "colecao" / f"{colecao['id']}.html").write_text(
            pagina_colecao(colecao, catalogo, total), encoding="utf-8")
        urls.append(f"{BASE}/colecao/{colecao['id']}")
    (site / "colecoes.html").write_text(
        pagina_colecoes(colecoes, catalogo, total), encoding="utf-8")
    urls.append(f"{BASE}/colecoes")
    (site / "paises.html").write_text(
        pagina_paises(catalogo, descobertas, total), encoding="utf-8")
    urls.append(f"{BASE}/paises")
    # rotas públicas dos grupos de leitura (perfis de leitor são dinâmicos)
    urls.append(f"{BASE}/grupos")
    for slug_grupo in ("contos", "conto-de-fadas", "fabula", "fantasia",
                       "filosofia", "poesia", "romance", "teatro", "terror"):
        urls.append(f"{BASE}/grupo/{slug_grupo}")
    garantir_metas_404_e_robots(site)

    total_sitemap = atualizar_sitemap(site / "sitemap.xml", urls)
    print(f"livros: {len(catalogo)} páginas "
          f"({min(tamanhos)}–{max(tamanhos)} bytes, média {sum(tamanhos)//len(tamanhos)})")
    print(f"institucionais: {', '.join(institucionais)}")
    print(f"autores: {len(por_autor)} · coleções: {len(colecoes)} + índice + países")
    print(f"sitemap: {total_sitemap} URLs")


if __name__ == "__main__":
    main()
