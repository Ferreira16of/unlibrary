#!/usr/bin/env python3
"""Aplica (idempotente) a exibição de capas externas da Open Library
no site/index.html: capaDe prefere capa_externa_url, fallback local
no onerror, crédito no rodapé e na página do livro, hero/vitrine via
src externo. Não baixa nem hospeda imagem."""
import os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "..", "site", "index.html")
s = open(PATH, encoding="utf-8").read()
original = s

if "capa_externa_url" not in s:
    antigo = 'const capaDe = l => l.capa_url || ("/edicoes/" + l.slug + "-capa.jpg");'
    novo = """/* Capa externa (Open Library) só exibida via src, sem baixar nem
   hospedar, conforme a documentação da Covers API. Livro com capa
   própria não tem capa_externa_url e usa a capa da casa. Se a externa
   falhar, volta pra capa local. */
const capaLocalDe = l => l.capa_url || ("/edicoes/" + l.slug + "-capa.jpg");
const capaDe = l => l.capa_externa_url || capaLocalDe(l);
const capaImg = (l, extra) =>
  '<img src="' + escapar(capaDe(l)) + '" alt="Capa de ' + escapar(l.titulo) + '"' +
  (l.capa_externa_url
    ? ' referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=\\'' +
      escapar(capaLocalDe(l)) + '\\'"'
    : "") +
  (extra || "") + ">";"""
    assert antigo in s, "âncora capaDe não encontrada"
    s = s.replace(antigo, novo, 1)

    antigo_card = """    '<span class="capa"><img src="' + escapar(capaDe(l)) + '" alt="Capa de ' + escapar(l.titulo) + '" loading="lazy"></span>' +"""
    novo_card = """    '<span class="capa">' + capaImg(l, ' loading="lazy"') + "</span>" +"""
    assert antigo_card in s, "âncora card não encontrada"
    s = s.replace(antigo_card, novo_card, 1)

    antigo_det = """      '<figure class="livro-capa"><img src="' + escapar(capaDe(l)) + '" alt="Capa de ' + escapar(l.titulo) + '"></figure>' +"""
    novo_det = """      '<figure class="livro-capa">' + capaImg(l) +
        (l.capa_externa_url
          ? '<figcaption class="capa-credito">Capa exibida via <a href="' +
            escapar(l.capa_externa_fonte || "https://openlibrary.org") +
            '" target="_blank" rel="noopener">Open Library</a></figcaption>'
          : "") +
      "</figure>" +"""
    assert antigo_det in s, "âncora detalhe não encontrada"
    s = s.replace(antigo_det, novo_det, 1)

if ".capa-credito{" not in s:
    ancora = ".livro-capa{position:sticky;top:92px}"
    assert ancora in s, "âncora CSS não encontrada"
    s = s.replace(ancora, ancora + """
.capa-credito{margin-top:10px;font-size:12.5px;color:var(--texto-suave);text-align:center}
.capa-credito a{color:inherit;text-decoration:underline;text-underline-offset:3px}""", 1)

if 'exibidas via <a href="https://openlibrary.org"' not in s:
    antigo = "sua estante te acompanha em qualquer aparelho</span>"
    if antigo in s:
        s = s.replace(antigo,
            'sua estante te acompanha em qualquer aparelho · '
            '<a href="https://openlibrary.org" target="_blank" rel="noopener">Open Library</a></span>', 1)
    else:
        ancora = '<span class="marca-rodape"><em>Un</em>Library</span>'
        assert ancora in s, "âncora rodapé não encontrada"
        s = s.replace(ancora, ancora +
            '\n    <span>'
            '<a href="https://openlibrary.org" target="_blank" rel="noopener">Open Library</a></span>', 1)

# Hero e vitrine da conta: Memórias Póstumas e Os Maias via src externo
for local, ext in [
    ("/edicoes/memorias-postumas-de-bras-cubas-capa.jpg",
     "https://covers.openlibrary.org/b/id/123152-L.jpg"),
    ("/edicoes/os-maias-capa.jpg",
     "https://covers.openlibrary.org/b/id/104218-L.jpg"),
]:
    s = s.replace(f'<img src="{local}" alt="" loading="eager">',
                  f'<img src="{ext}" alt="" loading="eager" referrerpolicy="no-referrer" '
                  f'onerror="this.onerror=null;this.src=\'{local}\'">')
    s = s.replace(f"'<img src=\"{local}\" alt=\"\">",
                  f"'<img src=\"{ext}\" alt=\"\" referrerpolicy=\"no-referrer\" "
                  f'onerror="this.onerror=null;this.src=\\\'{local}\\\'">')

if s != original:
    open(PATH, "w", encoding="utf-8").write(s)
    print("patch aplicado")
else:
    print("patch já estava aplicado")
print("capa_externa:", s.count("capa_externa"), "| covers.openlibrary:", s.count("covers.openlibrary"))
