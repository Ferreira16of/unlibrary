#!/usr/bin/env python3
"""Patch ancorado e idempotente: perfis de leitores, seguir e grupos.

Uso: aplicar_patch.py <index.html>  (edita no lugar; rodar de novo não duplica)
Âncoras são trechos estáveis da head atual; se uma âncora sumir, falha alto
em vez de publicar pela metade.
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).parent

PAGINAS = """
<!-- ===================== LEITOR (perfil público) ===================== -->
<div class="pagina" id="pagina-leitor">
  <main class="envoltura respiro">
    <div id="conteudo-leitor" aria-live="polite"></div>
  </main>
</div>

<!-- ===================== GRUPOS DE LEITURA ===================== -->
<div class="pagina" id="pagina-grupos">
  <main class="envoltura respiro">
    <div id="conteudo-grupos" aria-live="polite"></div>
  </main>
</div>

<!-- ===================== GRUPO ABERTO ===================== -->
<div class="pagina" id="pagina-grupo">
  <main class="envoltura respiro">
    <div id="conteudo-grupo" aria-live="polite"></div>
  </main>
</div>
"""

CARTAO_LANDING = """        <a class="comunidade-cartao" href="#/grupos">
          <h3>Grupos por gênero</h3>
          <p>Uma mesa pra romance, outra pra poesia, outra pra terror: entra no grupo do que você gosta de ler e pega a próxima leitura na conversa.</p>
          <span class="ir">Ver os grupos ›</span>
        </a>
"""


def trocar(html, ancora, substituto, nome):
    if ancora not in html:
        raise SystemExit(f"âncora sumiu ({nome}): {ancora[:90]!r}")
    return html.replace(ancora, substituto, 1)


def main():
    caminho = pathlib.Path(sys.argv[1])
    html = caminho.read_text(encoding="utf-8")
    if 'id="pagina-grupos"' in html and "__unlibSocial" in html:
        print("patch social já aplicado; nada a fazer")
        return
    # 1. menu principal: Grupos depois do Clube
    html = trocar(
        html,
        '<a href="#/clube" data-rota="clube" data-num="07">Clube</a>',
        '<a href="#/clube" data-rota="clube" data-num="07">Clube</a>\n'
        '      <a href="#/grupos" data-rota="grupos" data-num="08">Grupos</a>',
        "menu",
    )
    # 2. rodapé (grupo Comunidade; formato em lista ou link solto)
    if '<li><a href="#/clube">Clube do livro</a></li>' in html:
        html = trocar(
            html,
            '<li><a href="#/clube">Clube do livro</a></li>',
            '<li><a href="#/clube">Clube do livro</a></li>\n'
            '        <li><a href="#/grupos">Grupos de leitura</a></li>',
            "rodapé",
        )
    else:
        html = trocar(
            html,
            '<a href="#/clube">Clube do livro</a>',
            '<a href="#/clube">Clube do livro</a>\n'
            '      <a href="#/grupos">Grupos de leitura</a>',
            "rodapé",
        )
    # 3. cartão na seção Comunidade da landing, depois do cartão do clube
    ancora_clube = """          <span class="ir">Ver o livro do mês ›</span>
        </a>"""
    html = trocar(html, ancora_clube, ancora_clube + "\n" + CARTAO_LANDING.rstrip("\n"), "landing")
    # 4. páginas novas depois da página do clube
    ancora_pagina_clube = """<div class="pagina" id="pagina-clube">
  <main class="envoltura respiro">
    <div id="conteudo-clube" aria-live="polite"></div>
  </main>
</div>"""
    html = trocar(html, ancora_pagina_clube, ancora_pagina_clube + "\n" + PAGINAS, "páginas")
    # 5. CSS + JS próprios antes do script do service worker
    css = (AQUI / "social.css").read_text(encoding="utf-8")
    js = (AQUI / "social.js").read_text(encoding="utf-8")
    bloco = (
        "<!-- ===================== LEITORES E GRUPOS ===================== -->\n"
        "<style>\n" + css + "</style>\n<script>\n" + js + "</script>\n"
    )
    ancora_sw = """<script>
if ("serviceWorker" in navigator) {"""
    html = trocar(html, ancora_sw, bloco + ancora_sw, "bloco social")
    caminho.write_text(html, encoding="utf-8")
    print(f"patch social aplicado em {caminho} ({len(html.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
