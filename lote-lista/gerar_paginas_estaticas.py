#!/usr/bin/env python3
"""Gera as páginas estáticas indexáveis da UnLibrary.

Fonte de verdade: site/catalogo.json (400 livros, com sinopse, temas,
personagens, FAQ e bio do autor) e site/descobertas.json (coleções).
Nada aqui inventa texto de livro: cada página monta o que já existe no
catálogo. As páginas institucionais (sobre/contato/privacidade/termos)
têm copy própria neste arquivo, escrita a partir do que o site faz de
verdade (conta, estante, progresso, comentários, localStorage, Supabase
e Vercel como processadores).

Saídas:
  site/livro/<slug>.html   página substancial de cada livro (sem redirect)
  site/sobre.html, site/contato.html, site/privacidade.html, site/termos.html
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
.migalha a{color:var(--verde);text-decoration:none}.migalha a:hover{text-decoration:underline}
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
.rel-card{display:block;text-decoration:none;color:var(--texto);background:var(--superficie);
border:1px solid var(--linha);border-radius:14px;padding:14px}
.rel-card:hover{border-color:var(--verde)}
.rel-card img{display:block;width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;
border-radius:4px 9px 9px 4px;background:#e9dfc9;margin-bottom:12px}
.rel-card strong{display:block;font-family:Fraunces,Georgia,serif;font-size:18px;line-height:1.2}
.rel-card span{display:block;color:var(--suave);font-size:14px;margin-top:4px}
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,700;0,9..144,900;1,9..144,700&amp;family=Archivo:wght@400;500;600;700;800&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
{ld}<style>
{CSS}
</style>
</head>
<body>
<header class="topo">
  <div class="envoltura topo-inner">
    <a class="marca" href="/" aria-label="UnLibrary, página inicial">
      <img src="/icon-192-v2.png" alt="" width="34" height="34">
      <span class="nome"><em>Un</em>Library</span>
    </a>
    <nav aria-label="Navegação principal">
      <a href="/#/acervo">Acervo</a>
      <a href="/colecoes.html">Coleções</a>
      <a href="/paises.html">Países</a>
      <a href="/sobre.html">Sobre</a>
      <a href="/contato.html">Contato</a>
    </nav>
  </div>
</header>
"""


def rodape(total):
    return f"""
<footer>
  <div class="envoltura rodape">
    <span class="marca-rodape"><em>Un</em>Library</span>
    <nav aria-label="Rodapé">
      <a href="/">Início</a>
      <a href="/#/acervo">Acervo</a>
      <a href="/colecoes.html">Coleções</a>
      <a href="/paises.html">Países</a>
      <a href="/sobre.html">Sobre</a>
      <a href="/contato.html">Contato</a>
      <a href="/privacidade.html">Privacidade</a>
      <a href="/termos.html">Termos de uso</a>
      <a href="/#/estante">Estante</a>
      <a href="/#/conta">Minha conta</a>
    </nav>
    <p>{total} clássicos na grafia de hoje, para ler onde você estiver. Fala com a casa: <a href="mailto:{EMAIL}" style="color:#fffdf7">{EMAIL}</a></p>
  </div>
</footer>
</body>
</html>
"""


def pagina_livro(livro, catalogo, colecoes_do_livro, total):
    slug = livro["slug"]
    url = f"{BASE}/livro/{slug}.html"
    titulo_pagina = f"{livro['titulo']} — {livro['autor']} | UnLibrary"
    descricao = descricao_meta(livro.get("sinopse"))
    autor_url = f"/autor/{slug_autor(livro['autor'])}.html"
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
            {"@type": "ListItem", "position": 2, "name": "Acervo", "item": BASE + "/#/acervo"},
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
                f'<li><a href="/livro/{esc(x["slug"])}.html">{esc(x["titulo"])}</a> '
                f"<span>{esc(ano_texto(x.get('ano')))} · {esc(x.get('genero',''))}</span></li>"
                for x in outros[:8])
            corpo += (f"<h3>Outros livros de {esc(livro['autor'])} na casa</h3>"
                      f'<ul class="lista-links">{lista}</ul>')
        secoes.append(secao(f"Sobre {livro['autor']}", corpo))

    if colecoes_do_livro:
        links = "\n".join(
            f'<a href="/colecao/{esc(c["id"])}.html">{esc(c["titulo"])}</a>'
            for c in colecoes_do_livro)
        secoes.append(secao(
            "Nas coleções da casa",
            f"<p>{esc(livro['titulo'])} faz parte destas prateleiras montadas à mão:</p>"
            f'<div class="colecoes-linha">{links}</div>'
            '<p><a href="/colecoes.html">Ver todas as coleções</a> ou '
            '<a href="/paises.html">navegar pelos livros por país</a>.</p>'))
    else:
        secoes.append(secao(
            "Continue explorando",
            '<p><a href="/colecoes.html">Coleções da casa</a> · '
            '<a href="/paises.html">Livros por país</a> · '
            '<a href="/#/acervo">Acervo completo</a></p>'))

    rel = relacionados(livro, catalogo)
    if rel:
        cartoes = "\n".join(
            f'<a class="rel-card" href="/livro/{esc(x["slug"])}.html">'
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
    if epub:
        botoes_download += f'<a class="botao claro" href="{esc(epub)}" download>Baixar EPUB</a>'
    if pdf:
        botoes_download += f'<a class="botao claro" href="{esc(pdf)}" download>Baixar PDF</a>'

    return (
        cabecalho(titulo_pagina, descricao, url, og_tipo="book",
                  og_imagem=f"{BASE}/og/{slug}.jpg", json_ld=json_ld)
        + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/#/acervo">Acervo</a> /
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
        <a class="botao" href="/#/livro/{esc(slug)}">Abrir na UnLibrary</a>
        <a class="botao claro" href="/#/ler/{esc(slug)}">Ler aqui no navegador</a>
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
    url = f"{BASE}/{slug_pagina}.html"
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
             f'conta pra gente pelo <a href="/contato.html">contato</a>: é assim que a casa '
             "melhora, livro por livro.</p>"),
            ("De onde os livros vêm",
             "<p>São obras clássicas, de autores que já não estão entre nós há muito tempo, "
             f"reunidas numa edição só da casa: mesma cara, mesma grafia atual e mesmo "
             f"cuidado de apresentação em todos os {total}. A busca enxerga só os livros da "
             "coleção — o que aparece aqui, você pode abrir e ler.</p>"),
            ("Por onde começar",
             f'<p>Se a lista inteira assusta, começa pelas <a href="/#/colecoes">coleções '
             f"da casa</a> ({esc(nomes_colecoes)}): recortes montados à mão, cada um dizendo "
             'o critério dele. Ou abre o <a href="/#/acervo">acervo</a> e filtra por gênero, '
             "autor ou época — a busca também acha livro por trecho conhecido, tipo "
             "“olhos de ressaca”, e perdoa erro de digitação no nome do autor.</p>"
             '<p>Também dá pra navegar <a href="/#/paises">pelos países dos autores</a> e '
             "chegar em cada livro pela página do autor dele.</p>"),
            ("Falar com a casa",
             f'<p>Dúvida, erro num livro, pedido ou qualquer assunto da sua conta: escreve '
             f'pra <a href="mailto:{EMAIL}">{EMAIL}</a> ou passa na '
             '<a href="/contato.html">página de contato</a>. As regras do site estão nos '
             '<a href="/termos.html">termos de uso</a> e o que a gente guarda de dados, na '
             '<a href="/privacidade.html">política de privacidade</a>.</p>'),
        ]), total)

    contato = pagina_texto(
        "contato",
        "Contato | UnLibrary",
        f"Fala com a UnLibrary pelo email {EMAIL}: erro num livro, dúvida de conta, "
        "envio ao Kindle, pedido de clássico ou assunto de privacidade.",
        "Contato",
        "Fala <em>com a casa</em>.",
        "A UnLibrary é um projeto pequeno e o contato é direto, por email. "
        "Sem formulário, sem robô de atendimento fingindo ser gente.",
        f"""
<div class="cartao-contato">
  <p>Escreve pra gente:</p>
  <a class="email" href="mailto:{EMAIL}">{EMAIL}</a>
  <p style="margin-top:16px">Conta o assunto já no título do email — ajuda a gente a
  achar sua mensagem depois. A gente lê tudo; nem sempre dá pra responder na hora,
  mas nenhuma mensagem fica sem leitura.</p>
</div>
"""
        + secoes_texto([
            ("Assuntos que chegam por aqui",
             "<ul>"
             "<li><strong>Erro num livro:</strong> grafia estranha, trecho cortado, capa "
             "trocada, sinopse errada. Diz o título e, se der, o capítulo ou a página.</li>"
             "<li><strong>Conta e Kindle:</strong> confirmação que não chegou, envio que "
             "não apareceu na biblioteca do Kindle, troca do email do aparelho.</li>"
             "<li><strong>Pedido de livro:</strong> se é um clássico que você quer ver na "
             'casa, também dá pra <a href="/#/pedidos">pedir e votar nos pedidos</a> '
             "direto no site, com conta.</li>"
             "<li><strong>Privacidade e seus dados:</strong> pedir uma cópia do que a gente "
             "guarda sobre você, corrigir ou excluir sua conta e seus dados. É por este "
             'email, como explica a <a href="/privacidade.html">política de privacidade</a>.</li>'
             "<li><strong>Direitos:</strong> se você detém direitos sobre alguma obra, capa "
             "ou texto que está no site e acha que algo está errado, escreve contando o "
             "caso que a gente examina e responde.</li>"
             "</ul>"),
            ("Antes de escrever",
             "<p>Se o email de confirmação ou o livro enviado ao Kindle não apareceu, olha "
             "primeiro a caixa de spam e confirma se o remetente está nos seus contatos — "
             "endereço novo costuma cair lá. Pro Kindle receber, o email de envio precisa "
             "estar na lista de remetentes aprovados da sua conta Amazon; o passo a passo "
             'fica em <a href="/#/conta">Minha conta</a>, depois de entrar.</p>'),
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
             "sua conta e seus dados. Comentário seu você mesmo apaga na página do livro; "
             "pro resto, escreve do email da sua conta pra "
             f'<a href="mailto:{EMAIL}">{EMAIL}</a> dizendo o que você quer. '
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
             f'Conta pra gente em <a href="mailto:{EMAIL}">{EMAIL}</a> que a gente corrige.</p>'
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
             f'reconhece — escreve pra <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>'),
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
             "texto presente no site e entende que algo está incorreto, escreve pra "
             f'<a href="mailto:{EMAIL}">{EMAIL}</a> contando o caso: a gente examina e '
             "responde.</p>"),
            ("Mudanças nestes termos",
             "<p>Se as regras mudarem, esta página é atualizada e a data de revisão muda. "
             "Continuar usando o site depois da mudança significa aceitar a versão nova. "
             'O que a gente guarda de dados está na <a href="/privacidade.html">política '
             "de privacidade</a>.</p>"),
        ]), total)

    return {"sobre": sobre, "contato": contato,
            "privacidade": privacidade, "termos": termos}


def cartoes_livros(livros):
    return "\n".join(
        f'<a class="rel-card" href="/livro/{esc(x["slug"])}.html">'
        f'<img src="{esc(capa_de(x))}" alt="Capa de {esc(x["titulo"])}" '
        f'width="400" height="600" loading="lazy" decoding="async">'
        f"<strong>{esc(x['titulo'])}</strong>"
        f"<span>{esc(x['autor'])} · {esc(ano_texto(x.get('ano')))}</span></a>"
        for x in livros)


def pagina_autor(nome, livros, pais, total):
    slug = slug_autor(nome)
    url = f"{BASE}/autor/{slug}.html"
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
            {"@type": "ListItem", "position": 2, "name": "Autores", "item": BASE + "/paises.html"},
            {"@type": "ListItem", "position": 3, "name": nome, "item": url}]}]}
    meta = " · ".join(x for x in [
        pais or "",
        f"{len(livros)} {'livro' if len(livros) == 1 else 'livros'} no acervo",
        (f"de {ano_texto(min(anos))} a {ano_texto(max(anos))}" if anos else ""),
        " · ".join(generos[:4])] if x)
    lista = "\n".join(
        f'<li><a href="/livro/{esc(x["slug"])}.html">{esc(x["titulo"])}</a> '
        f"<span>{esc(ano_texto(x.get('ano')))} · {esc(x.get('genero',''))}</span></li>"
        for x in livros)
    return (
        cabecalho(f"{nome} | UnLibrary", descricao, url, json_ld=json_ld)
        + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/#/acervo">Acervo</a> / Autor / {esc(nome)}
  </nav>
  <div style="padding-block:34px 10px;max-width:78ch">
    <p class="sobrelinha">Autor no acervo{(' · ' + esc(pais)) if pais else ''}</p>
    <h1>{esc(nome)}</h1>
    <p class="meta-linha">{esc(meta)}</p>
    <div class="acoes">
      <a class="botao" href="/#/autor/{esc(slug)}">Abrir no site</a>
      <a class="botao claro" href="/#/acervo">Explorar o acervo</a>
    </div>
  </div>
  <section class="secao"><h2><span class="num">01</span>Quem foi</h2>
{paragrafos(bio) if bio else '<p>Os livros abaixo são o que a casa tem deste autor.</p>'}
  </section>
  <section class="secao" style="max-width:none"><h2><span class="num">02</span>Na estante da casa</h2>
    <div class="relacionados">{cartoes_livros(livros)}</div>
  </section>
  <section class="secao"><h2><span class="num">03</span>Lista completa</h2>
    <ul class="lista-links">{lista}</ul>
    <p><a href="/colecoes.html">Coleções da casa</a> · <a href="/paises.html">Livros por país</a></p>
  </section>
</main>
"""
        + rodape(total))


def pagina_colecao(colecao, catalogo, total):
    por_slug = {l["slug"]: l for l in catalogo}
    livros = [por_slug[s] for s in (colecao.get("livros") or []) if s in por_slug]
    url = f"{BASE}/colecao/{colecao['id']}.html"
    descricao = descricao_meta(colecao.get("descricao"))
    json_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": colecao["titulo"], "url": url,
         "description": descricao, "inLanguage": "pt-BR"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Coleções", "item": BASE + "/colecoes.html"},
            {"@type": "ListItem", "position": 3, "name": colecao["titulo"], "item": url}]}]}
    lista = "\n".join(
        f'<li><a href="/livro/{esc(x["slug"])}.html">{esc(x["titulo"])}</a> '
        f"<span>{esc(x['autor'])} · {esc(ano_texto(x.get('ano')))}</span></li>"
        for x in livros)
    return (
        cabecalho(f"{colecao['titulo']} — coleção | UnLibrary", descricao, url, json_ld=json_ld)
        + f"""
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/colecoes.html">Coleções</a> / {esc(colecao['titulo'])}
  </nav>
  <div style="padding-block:34px 10px;max-width:78ch">
    <p class="sobrelinha">Coleção da casa · {len(livros)} livros</p>
    <h1>{esc(colecao['titulo'])}</h1>
    <p class="lede">{esc(colecao.get('descricao',''))}</p>
    <p style="margin-top:18px"><strong>Como entrou:</strong> {esc(colecao.get('criterio',''))}</p>
    <div class="acoes">
      <a class="botao" href="/#/colecao/{esc(colecao['id'])}">Abrir no site</a>
      <a class="botao claro" href="/colecoes.html">Todas as coleções</a>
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
    url = f"{BASE}/colecoes.html"
    descricao = ("Seis prateleiras montadas à mão na UnLibrary: pra começar, Machado "
                 "completo, terror clássico, contos de fadas, Monteiro Lobato inteiro "
                 "e quem matou. Cada coleção diz o critério dela.")
    blocos = []
    for c in colecoes:
        blocos.append(
            f'<div class="tema"><h3><a href="/colecao/{esc(c["id"])}.html">{esc(c["titulo"])}</a></h3>'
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
  <p class="lede">Seis recortes do acervo pra você não precisar encarar os {total} livros
  de uma vez. Cada coleção diz o critério dela, sem número inventado.</p>
  <section class="secao"><div class="temas">{''.join(blocos)}</div>
  <p style="margin-top:20px">Quer outro recorte? <a href="/paises.html">Vê os livros por país</a>
  ou <a href="/#/acervo">filtra o acervo do seu jeito</a>.</p></section>
</main>
"""
        + rodape(total))


def pagina_paises(catalogo, descobertas, total):
    url = f"{BASE}/paises.html"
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
            f'<li><a href="/livro/{esc(x["slug"])}.html">{esc(x["titulo"])}</a> '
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
    removidas = {BASE + "/#/clube"}
    existentes = [u for u in re.findall(r"<loc>([^<]+)</loc>", texto)
                  if u not in removidas]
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
        urls.append(f"{BASE}/livro/{livro['slug']}.html")

    institucionais = paginas_institucionais(catalogo, descobertas)
    for nome, pagina in institucionais.items():
        (site / f"{nome}.html").write_text(pagina, encoding="utf-8")
        urls.append(f"{BASE}/{nome}.html")

    pais_por_autor = descobertas.get("pais_por_autor") or {}
    por_autor = {}
    for livro in catalogo:
        por_autor.setdefault(livro["autor"], []).append(livro)
    (site / "autor").mkdir(parents=True, exist_ok=True)
    for nome, livros in por_autor.items():
        slug = slug_autor(nome)
        (site / "autor" / f"{slug}.html").write_text(
            pagina_autor(nome, livros, pais_por_autor.get(nome), total), encoding="utf-8")
        urls.append(f"{BASE}/autor/{slug}.html")
    (site / "colecao").mkdir(parents=True, exist_ok=True)
    for colecao in colecoes:
        (site / "colecao" / f"{colecao['id']}.html").write_text(
            pagina_colecao(colecao, catalogo, total), encoding="utf-8")
        urls.append(f"{BASE}/colecao/{colecao['id']}.html")
    (site / "colecoes.html").write_text(
        pagina_colecoes(colecoes, catalogo, total), encoding="utf-8")
    urls.append(f"{BASE}/colecoes.html")
    (site / "paises.html").write_text(
        pagina_paises(catalogo, descobertas, total), encoding="utf-8")
    urls.append(f"{BASE}/paises.html")
    # rotas públicas dos grupos de leitura (perfis de leitor são dinâmicos)
    urls.append(f"{BASE}/#/grupos")
    for slug_grupo in ("contos", "conto-de-fadas", "fabula", "fantasia",
                       "filosofia", "poesia", "romance", "teatro", "terror"):
        urls.append(f"{BASE}/#/grupo/{slug_grupo}")
    garantir_metas_404_e_robots(site)

    total_sitemap = atualizar_sitemap(site / "sitemap.xml", urls)
    print(f"livros: {len(catalogo)} páginas "
          f"({min(tamanhos)}–{max(tamanhos)} bytes, média {sum(tamanhos)//len(tamanhos)})")
    print(f"institucionais: {', '.join(institucionais)}")
    print(f"autores: {len(por_autor)} · coleções: {len(colecoes)} + índice + países")
    print(f"sitemap: {total_sitemap} URLs")


if __name__ == "__main__":
    main()
