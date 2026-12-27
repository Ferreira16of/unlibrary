#!/usr/bin/env python3
"""
Gera todas as capas da UnLibrary no estilo da referência
(O Mercador de Veneza): padrão sutil de círculos concêntricos, moldura
fina creme, caixa creme central com moldura interna fina, autor em
caixa alta espaçada, fio curto vermelho, título serifado pesado, frase
do livro em itálico e ano embaixo. Estrutura e tipografia sempre
iguais; só a cor de fundo varia — paleta editorial profunda por família
de gênero, com o tom de cada livro escolhido de forma determinística
pelo slug (mesmo livro, mesma cor, pra sempre).

Uso:
    python3 gerar_capas_padrao.py              # gera todas em /tmp/capas-novas/
    python3 gerar_capas_padrao.py --amostra    # só a folha de contato (12 capas)

Catálogo: https://unlib.vercel.app/catalogo-leve.json (baixado se faltar).
Fontes: Fraunces + Archivo do próprio site
(~/workspace/projects/biblioteca-mcp/site/fontes/*.woff2), convertidas
e instanciadas para TTF em /tmp/capas-novas/fontes/ na primeira execução.
Saída: JPG 1600x2400 em /tmp/capas-novas/<slug>.jpg
"""
import hashlib
import json
import os
import re
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
CATALOGO_URL = "https://unlib.vercel.app/catalogo-leve.json"
CATALOGO = os.path.join(BASE, "catalogo-leve.json")
FONTES_SITE = os.path.expanduser(
    "~/workspace/projects/biblioteca-mcp/site/fontes")
FONTES_TTF = os.path.join(BASE, "fontes")

W, H = 1600, 2400
CREME = (248, 244, 233)       # #F8F4E9, caixa central

# Paleta editorial profunda (decisão de Anthony, 2026-12-27: variar só
# a cor de fundo; estrutura e tipografia intocadas). Todos os tons são
# escuros o bastante pra caixa creme e a moldura fina lerem igual em
# qualquer cor. O verde #15524B da referência continua na paleta.
CORES = {
    "verde": (21, 82, 75),        # #15524B, o da referência
    "vinho": (107, 34, 55),       # #6B2237
    "azul": (31, 58, 95),         # #1F3A5F
    "ameixa": (67, 40, 79),       # #43284F
    "terracota": (138, 59, 38),   # #8A3B26
    "ocre": (122, 88, 26),        # #7A581A
    "oliva": (74, 86, 34),        # #4A5622
    "petroleo": (23, 82, 99),     # #175263
    "rosa": (122, 51, 72),        # #7A3348
    "cafe": (78, 52, 40),         # #4E3428
    "ardosia": (51, 65, 85),      # #334155
    "noite": (43, 33, 53),        # #2B2135
}

# Família de gênero -> cores possíveis. Dentro da família, o slug
# escolhe o tom: livros vizinhos na grade não repetem a mesma cor,
# e o mesmo livro nunca muda de cor entre gerações.
FAMILIAS = [
    (("terror", "horror", "gótico", "gotico", "mistério", "misterio"),
     ("noite", "vinho", "ardosia", "ameixa")),
    (("ficção científica", "ficcao cientifica", "científica"),
     ("azul", "petroleo", "ardosia", "noite")),
    (("fantasia",),
     ("ameixa", "petroleo", "verde", "azul", "vinho")),
    (("fadas", "infantil", "infantojuvenil", "fábula", "fabula"),
     ("verde", "ocre", "terracota", "azul", "ameixa", "rosa")),
    (("poesia", "poema", "epopeia", "épica", "epica"),
     ("ameixa", "vinho", "azul", "oliva", "rosa")),
    (("filosofia", "ensaio", "tratado", "psicanálise", "espiritismo",
      "espírita", "hermética", "estratégia", "autoajuda",
      "desenvolvimento", "não-ficção", "sermão", "panfleto", "carta"),
     ("ardosia", "cafe", "azul", "verde", "oliva")),
    (("teatro", "tragédia", "tragedia", "comédia", "comedia"),
     ("verde", "vinho", "ocre", "terracota")),
    (("aventura", "policial", "cavalaria"),
     ("terracota", "petroleo", "cafe", "azul", "oliva")),
    (("conto", "novela", "crônica", "cronica", "sátira", "satira"),
     ("petroleo", "oliva", "vinho", "ardosia", "terracota", "ameixa")),
    (("romance",),
     ("vinho", "azul", "ameixa", "terracota", "verde", "rosa", "cafe")),
]
CORES_PADRAO = tuple(CORES)


def cor_do_livro(livro):
    """Cor de fundo determinística: família do gênero + hash do slug."""
    texto = ((livro.get("genero") or "") + " " +
             (livro.get("subgenero") or "")).lower()
    opcoes = CORES_PADRAO
    for chaves, cores in FAMILIAS:
        if any(chave in texto for chave in chaves):
            opcoes = cores
            break
    indice = int(hashlib.md5(livro["slug"].encode()).hexdigest(), 16)
    return CORES[opcoes[indice % len(opcoes)]]


def clarear(cor, fator=0.14):
    """Um tom acima do fundo, para os círculos do padrão."""
    return tuple(round(c + (255 - c) * fator) for c in cor)


def moldura(cor):
    """Moldura externa: creme tingido levemente pela cor do fundo."""
    return tuple(round(creme * 0.78 + c * 0.22)
                 for creme, c in zip((198, 210, 200), cor))
CREME_INTERNA = (186, 177, 158)  # moldura interna da caixa
TINTA = (36, 33, 29)          # título/autor
TINTA_SUAVE = (82, 76, 68)    # frase e ano
VERMELHO = (166, 58, 50)      # fio curto

# Caixa creme central (proporções medidas na referência 640x960, x2.5)
CAIXA = (220, 690, 1380, 1790)
LARGURA_TEXTO = 990           # largura útil dentro da caixa
CX = W // 2


# ---------------------------------------------------------------- fontes
def preparar_fontes():
    """Converte os woff2 do site em TTF instanciados (peso fixo)."""
    os.makedirs(FONTES_TTF, exist_ok=True)
    alvos = {
        # nome_saida: (arquivo_site, eixos)
        "fraunces-black.ttf": ("fraunces-latin.woff2",
                               {"wght": 900, "opsz": 64}),
        "fraunces-italico.ttf": ("fraunces-italico-latin.woff2",
                                 {"wght": 640, "opsz": 40}),
        "archivo.ttf": ("archivo-latin.woff2", {"wght": 480}),
    }
    caminhos = {}
    for saida, (origem, eixos) in alvos.items():
        destino = os.path.join(FONTES_TTF, saida)
        caminhos[saida] = destino
        if os.path.exists(destino):
            continue
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
        fonte = TTFont(os.path.join(FONTES_SITE, origem))
        instantiateVariableFont(fonte, eixos, inplace=True)
        fonte.flavor = None
        fonte.save(destino)
    return caminhos


FONTES = preparar_fontes()


def fonte(nome, tamanho):
    return ImageFont.truetype(FONTES[nome], tamanho)


# ---------------------------------------------------------------- texto
def largura(draw, texto, fnt, tracking=0):
    if not texto:
        return 0
    w = draw.textlength(texto, font=fnt)
    return w + tracking * (len(texto) - 1)


def desenhar_centralizado(draw, y, texto, fnt, cor, tracking=0):
    """Desenha texto centrado em CX com tracking opcional. Retorna altura."""
    total = largura(draw, texto, fnt, tracking)
    x = CX - total / 2
    if tracking == 0:
        draw.text((x, y), texto, font=fnt, fill=cor)
    else:
        for ch in texto:
            draw.text((x, y), ch, font=fnt, fill=cor)
            x += draw.textlength(ch, font=fnt) + tracking
    bbox = draw.textbbox((0, 0), texto, font=fnt)
    return bbox[3] - bbox[1]


def quebrar(draw, texto, fnt, largura_max):
    """Quebra em linhas equilibradas (DP minimizando o serrilhado)."""
    palavras = texto.split()
    if not palavras:
        return []
    n = len(palavras)
    # custo[i] = melhor custo para quebrar palavras[i:]
    INF = float("inf")
    custo = [INF] * (n + 1)
    custo[n] = 0
    proxima = [n] * (n + 1)
    for i in range(n - 1, -1, -1):
        linha = ""
        for j in range(i, n):
            linha = palavras[j] if j == i else linha + " " + palavras[j]
            w = draw.textlength(linha, font=fnt)
            if w > largura_max and j > i:
                break
            folga = largura_max - w
            # última linha não paga serrilhado; cada linha extra paga
            # penalidade, senão a quebra prefere muitas linhas curtas
            c = 0 if j == n - 1 else folga * folga + (0.28 * largura_max) ** 2
            if w > largura_max:
                c += 10 * (w - largura_max) ** 2
            if c + custo[j + 1] < custo[i]:
                custo[i] = c + custo[j + 1]
                proxima[i] = j + 1
    linhas, i = [], 0
    while i < n:
        j = proxima[i]
        linhas.append(" ".join(palavras[i:j]))
        i = j
    return linhas


def ajustar_titulo(draw, titulo):
    """Maior corpo que cabe em até 4 linhas na zona do título.

    Tetos por nº de linhas para a coleção ficar coesa na grade:
    1 linha até 196, 2 linhas até 168, 3-4 linhas até 150.
    """
    melhor = None
    for tamanho in range(196, 76, -4):
        fnt = fonte("fraunces-black.ttf", tamanho)
        linhas = quebrar(draw, titulo, fnt, LARGURA_TEXTO)
        altura_linha = tamanho * 1.08
        if len(linhas) > 4 or altura_linha * len(linhas) > 520:
            continue
        if any(draw.textlength(l, font=fnt) > LARGURA_TEXTO + 2
               for l in linhas):
            continue
        teto = {1: 196, 2: 168}.get(len(linhas), 150)
        if tamanho > teto:
            continue
        # prefere corpo grande, mas penaliza linha extra desnecessária
        pontos = tamanho - 14 * max(0, len(linhas) - 2)
        if melhor is None or pontos > melhor[0]:
            melhor = (pontos, tamanho, linhas)
    _, tamanho, linhas = melhor
    return fonte("fraunces-black.ttf", tamanho), linhas, tamanho * 1.08


def truncar_frase(frase, limite=118):
    """Corta a citação com elegância: prefere fim de frase/cláusula."""
    frase = re.sub(r"\s+", " ", frase).strip()
    frase = frase.strip("“”\"")
    if len(frase) <= limite:
        return frase
    trecho = frase[:limite]
    # fim de frase dentro do limite (mas não cedo demais)
    for sep in (". ", "? ", "! ", "; ", " — ", ", "):
        pos = trecho.rfind(sep)
        if pos >= limite * 0.55:
            corte = trecho[:pos + (1 if sep[0] in ".?!" else 0)].strip()
            return corte if sep[0] in ".?!" else corte + "…"
    corte = trecho.rsplit(" ", 1)[0].rstrip(",;:—-")
    return corte + "…"


def ajustar_frase(draw, citacao, max_linhas=3):
    """Frase em itálico; reduz corpo/trunca se preciso."""
    frase = truncar_frase(citacao)
    for tamanho in (48, 45, 42):
        fnt = fonte("fraunces-italico.ttf", tamanho)
        linhas = quebrar(draw, frase, fnt, 940)
        if len(linhas) <= max_linhas:
            return fnt, linhas, tamanho * 1.22
    # último recurso: encurta até caber em 3 linhas
    fnt = fonte("fraunces-italico.ttf", 42)
    while len(quebrar(draw, frase, fnt, 940)) > max_linhas and " " in frase:
        frase = frase.rstrip("…").rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return fnt, quebrar(draw, frase, fnt, 940), 42 * 1.22


def ajustar_autor(draw, autor):
    """Autor em caixa alta espaçada; reduz corpo/tracking se for longo."""
    texto = autor.upper()
    for tamanho, tracking in ((44, 11), (42, 9), (40, 7), (37, 5), (34, 4)):
        fnt = fonte("archivo.ttf", tamanho)
        if largura(draw, texto, fnt, tracking) <= LARGURA_TEXTO:
            return texto, fnt, tracking
    return texto, fonte("archivo.ttf", 32), 3


def formatar_ano(ano):
    return f"{abs(ano)} a.C." if ano < 0 else str(ano)


# ---------------------------------------------------------------- capa
def gerar_capa(livro):
    fundo = cor_do_livro(livro)
    padrao = clarear(fundo)
    img = Image.new("RGB", (W, H), fundo)
    draw = ImageDraw.Draw(img)

    # padrão sutil de círculos concêntricos
    for cy in range(130, H, 200):
        for cx in range(130, W, 200):
            draw.ellipse([cx - 37, cy - 37, cx + 37, cy + 37],
                         outline=padrao, width=3)
            draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26],
                         outline=padrao, width=2)

    # moldura fina externa
    draw.rectangle([64, 64, W - 64, H - 64], outline=moldura(fundo), width=3)

    # caixa creme central + moldura interna fina
    draw.rectangle(CAIXA, fill=CREME)
    x0, y0, x1, y1 = CAIXA
    draw.rectangle([x0 + 30, y0 + 30, x1 - 30, y1 - 30],
                   outline=CREME_INTERNA, width=2)

    # autor
    autor, f_autor, tracking = ajustar_autor(draw, livro["autor"])
    desenhar_centralizado(draw, 792, autor, f_autor, TINTA, tracking)

    # fio curto vermelho
    draw.rectangle([CX - 85, 888, CX + 85, 893], fill=VERMELHO)

    # título
    f_titulo, linhas, altura_linha = ajustar_titulo(draw, livro["titulo"])
    y = 952
    for linha in linhas:
        desenhar_centralizado(draw, y, linha, f_titulo, TINTA)
        y += altura_linha

    # frase do livro
    # título de 3+ linhas: frase em até 2 linhas, longe do ano
    f_frase, linhas_frase, altura_frase = ajustar_frase(
        draw, livro["citacao"], max_linhas=2 if len(linhas) >= 3 else 3)
    y += 46
    for linha in linhas_frase:
        desenhar_centralizado(draw, y, linha, f_frase, TINTA_SUAVE)
        y += altura_frase

    # ano, fixo perto da base da caixa
    desenhar_centralizado(draw, 1662, formatar_ano(livro["ano"]),
                          fonte("archivo.ttf", 44), TINTA_SUAVE, tracking=7)
    return img


# ---------------------------------------------------------------- main
def carregar_catalogo():
    if not os.path.exists(CATALOGO):
        urllib.request.urlretrieve(CATALOGO_URL, CATALOGO)
    with open(CATALOGO, encoding="utf-8") as f:
        return json.load(f)


AMOSTRA = [  # 12 variadas: título curto/longo, autor longo, frase longa, a.C.
    "eu", "dom-casmurro", "memorias-postumas-de-bras-cubas",
    "a-maravilhosa-viagem-de-nils-holgersson", "iliada",
    "como-fazer-amigos-e-influenciar-pessoas", "til",
    "recordacoes-do-escrivao-isaias-caminha", "o-mercador-de-veneza",
    "a-bela-e-a-fera", "dom-quixote", "os-miseraveis",
]


def folha_de_contato(livros, destino):
    por_slug = {l["slug"]: l for l in livros}
    escolhidos = [por_slug[s] for s in AMOSTRA if s in por_slug]
    # completa com extremos reais se algum slug da lista não existir
    if len(escolhidos) < 12:
        extremos = sorted(livros, key=lambda l: len(l["titulo"]),
                          reverse=True)
        for livro in extremos:
            if livro not in escolhidos:
                escolhidos.append(livro)
            if len(escolhidos) == 12:
                break
    cols, tw, th, rotulo = 4, 400, 600, 40
    rows = (len(escolhidos) + cols - 1) // cols
    folha = Image.new("RGB", (cols * tw, rows * (th + rotulo)),
                      (24, 24, 24))
    draw = ImageDraw.Draw(folha)
    f_rotulo = fonte("archivo.ttf", 22)
    for i, livro in enumerate(escolhidos):
        capa = gerar_capa(livro).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + rotulo)
        folha.paste(capa, (x, y))
        draw.text((x + 12, y + th + 8), livro["slug"][:34],
                  font=f_rotulo, fill=(230, 230, 230))
    folha.save(destino, quality=90)
    return [l["slug"] for l in escolhidos]


def main():
    livros = carregar_catalogo()
    if "--amostra" in sys.argv:
        destino = os.path.join(BASE, "folha-de-contato.jpg")
        slugs = folha_de_contato(livros, destino)
        print(f"folha de contato: {destino} ({len(slugs)} capas)")
        print("\n".join(slugs))
        return
    for i, livro in enumerate(livros, 1):
        capa = gerar_capa(livro)
        capa.save(os.path.join(BASE, livro["slug"] + ".jpg"),
                  quality=90, subsampling=1)
        if i % 100 == 0 or i == len(livros):
            print(f"{i}/{len(livros)}")
    destino = os.path.join(BASE, "folha-de-contato.jpg")
    folha_de_contato(livros, destino)
    print(f"pronto: {len(livros)} capas + {destino}")


if __name__ == "__main__":
    main()
