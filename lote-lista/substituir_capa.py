#!/usr/bin/env python3
"""Substitui a capa de um livro pela arte enviada pelo Anthony.

Uso:
    python3 lote-lista/substituir_capa.py <slug> <arquivo-da-arte>

A arte original fica guardada em capas-anthony/<slug>.<extensao>.
A capa publicada sai em 1600x2400 (2:3) com a arte INTEIRA dentro:
redimensiona proporcionalmente e completa a sobra repetindo a borda,
nunca estica e nunca corta. Atualiza site, EPUB (capa.jpg), PDF
(primeira página, proporcional e centrada) e a imagem OG do livro.
Não publica: confira e publique pelo git depois.
"""
import io
import json
import os
import re
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(BASE, "..")
SITE = os.path.join(RAIZ, "site")
INBOX = os.path.join(RAIZ, "capas-anthony")
LARGURA, ALTURA = 1600, 2400


def normalizar(origem):
    """Arte inteira em 1600x2400, sem esticar nem cortar."""
    arte = Image.open(origem).convert("RGB")
    escala = min(LARGURA / arte.width, ALTURA / arte.height)
    nova = arte.resize(
        (max(1, round(arte.width * escala)), max(1, round(arte.height * escala))),
        Image.LANCZOS,
    )
    capa = Image.new("RGB", (LARGURA, ALTURA))
    x = (LARGURA - nova.width) // 2
    y = (ALTURA - nova.height) // 2
    capa.paste(nova, (x, y))
    # Completa a sobra repetindo a linha/coluna da borda da arte.
    if x > 0:
        capa.paste(nova.crop((0, 0, 1, nova.height)).resize((x, nova.height)), (0, y))
        capa.paste(
            nova.crop((nova.width - 1, 0, nova.width, nova.height)).resize(
                (LARGURA - x - nova.width, nova.height)
            ),
            (x + nova.width, y),
        )
    if y > 0:
        capa.paste(nova.crop((0, 0, nova.width, 1)).resize((nova.width, y)), (x, 0))
        capa.paste(
            nova.crop((0, nova.height - 1, nova.width, nova.height)).resize(
                (nova.width, ALTURA - y - nova.height)
            ),
            (x, y + nova.height),
        )
    if x > 0 and y > 0:  # cantos
        for cx, cy, px, py in (
            (0, 0, 0, 0),
            (x + nova.width, 0, nova.width - 1, 0),
            (0, y + nova.height, 0, nova.height - 1),
            (x + nova.width, y + nova.height, nova.width - 1, nova.height - 1),
        ):
            cor = nova.getpixel((px, py))
            capa.paste(
                Image.new(
                    "RGB",
                    (x if cx == 0 else LARGURA - cx, y if cy == 0 else ALTURA - cy),
                    cor,
                ),
                (cx, cy),
            )
    return capa


def trocar_no_epub(caminho, capa_bytes):
    tmp = caminho + ".tmp"
    with zipfile.ZipFile(caminho) as entrada, zipfile.ZipFile(tmp, "w") as saida:
        for item in entrada.infolist():
            dados = capa_bytes if item.filename == "OEBPS/capa.jpg" else entrada.read(item.filename)
            # mimetype precisa ser o primeiro e sem compressão.
            compressao = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            saida.writestr(item.filename, dados, compress_type=compressao)
    os.replace(tmp, caminho)


def trocar_no_pdf(caminho, capa, capa_bytes):
    """Troca o XObject da capa e centra a arte proporcional na 1ª página."""
    dados = open(caminho, "rb").read()
    objetos = {}
    for m in re.finditer(rb"(\d+) 0 obj\n(.*?)\nendobj\n", dados, re.S):
        objetos[int(m.group(1))] = m.group(2)
    if not objetos:
        raise RuntimeError("PDF sem objetos legíveis: " + caminho)
    img_id = None
    for num, corpo in objetos.items():
        if b"/Subtype /Image" in corpo:
            img_id = num
            break
    if img_id is None:
        raise RuntimeError("PDF sem imagem de capa: " + caminho)
    objetos[img_id] = (
        b"<< /Type /XObject /Subtype /Image /Width %d /Height %d "
        b"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode "
        b"/Length %d >>\nstream\n" % (capa.width, capa.height, len(capa_bytes))
        + capa_bytes
        + b"\nendstream"
    )
    # Primeira página: acha a página cujo conteúdo desenha /Capa e ajusta a matriz.
    for num, corpo in list(objetos.items()):
        if b"/Capa Do" not in corpo:
            continue
        m = re.search(rb"q ([\d.]+) 0 0 ([\d.]+) ([\d.]+) ([\d.]+) cm /Capa Do Q", corpo)
        if not m:
            continue
        pagina_w = float(m.group(1)) + 2 * float(m.group(3))
        pagina_h = float(m.group(2)) + 2 * float(m.group(4))
        escala = min(pagina_w / capa.width, pagina_h / capa.height)
        w, h = capa.width * escala, capa.height * escala
        x, y = (pagina_w - w) / 2, (pagina_h - h) / 2
        novo = b"q %.2f 0 0 %.2f %.2f %.2f cm /Capa Do Q" % (w, h, x, y)
        corpo = corpo[: m.start()] + novo + corpo[m.end() :]
        corpo = re.sub(rb"/Length \d+", b"/Length %d" % (len(corpo.split(b"stream\n", 1)[1].rsplit(b"\nendstream", 1)[0])), corpo, count=1)
        objetos[num] = corpo
        break
    trailer = re.search(rb"trailer\n(<<.*?>>)\nstartxref", dados, re.S)
    if not trailer:
        raise RuntimeError("PDF sem trailer: " + caminho)
    saida = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for num in sorted(objetos):
        offsets[num] = len(saida)
        saida += b"%d 0 obj\n" % num + objetos[num] + b"\nendobj\n"
    xref = len(saida)
    total = max(objetos) + 1
    saida += b"xref\n0 %d\n0000000000 65535 f \n" % total
    for num in range(1, total):
        saida += b"%010d 00000 n \n" % offsets.get(num, 0)
    dic = re.sub(rb"/Size \d+", b"/Size %d" % total, trailer.group(1))
    if b"/Info" not in dic:  # trailer antigo pode vir sem Info; não perder metadados
        for num, corpo in objetos.items():
            if b"/Title" in corpo and b"/Author" in corpo and b"/Type /Page" not in corpo:
                dic = dic[:-2] + b" /Info %d 0 R >>" % num
                break
    saida += b"trailer\n" + dic + b"\nstartxref\n%d\n%%%%EOF" % xref
    open(caminho, "wb").write(saida)


def fonte(tam):
    import glob

    for p in glob.glob("/usr/share/fonts/**/DejaVuSerif-Bold.ttf", recursive=True):
        return ImageFont.truetype(p, tam)
    return ImageFont.load_default()


def quebrar(texto, f, largura, d):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if d.textlength(teste, font=f) <= largura:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def gerar_og(livro, capa):
    """Mesmo sistema de gerar_og.py, só para este livro."""
    destino = os.path.join(SITE, "og", livro["slug"] + ".jpg")
    fundo_cor = capa.resize((1, 1)).getpixel((0, 0))
    S, W, H = 2, 1200 * 2, 630 * 2
    im = Image.new("RGB", (W, H), fundo_cor)
    d = ImageDraw.Draw(im)
    m = 28 * S
    d.rectangle([m, m, W - m, H - m], outline=(244, 239, 228), width=3 * S)
    d.rectangle([m + 12 * S, m + 12 * S, W - m - 12 * S, H - m - 12 * S], outline=(244, 239, 228), width=2 * S)
    altura = H - 110 * S
    largura = int(altura * 2 / 3)
    capa_r = capa.resize((largura, altura), Image.LANCZOS)
    x0, y0 = 64 * S, 55 * S
    d.rectangle([x0 - 6 * S, y0 - 6 * S, x0 + largura + 6 * S, y0 + altura + 6 * S], fill=(244, 239, 228))
    im.paste(capa_r, (x0, y0))
    rx0, rx1, ry0, ry1 = x0 + largura + 56 * S, W - 64 * S, 90 * S, H - 90 * S
    d.rectangle([rx0, ry0, rx1, ry1], fill=(244, 239, 228))
    cx = (rx0 + rx1) // 2
    largura_texto = rx1 - rx0 - 70 * S
    d.text((cx, ry0 + 52 * S), livro["autor"].upper(), font=fonte(21 * S), fill=(110, 92, 60), anchor="mm")
    tam = 54 * S
    while tam > 26 * S:
        linhas = quebrar(livro["titulo"], fonte(tam), largura_texto, d)
        if len(linhas) <= 3:
            break
        tam -= 4 * S
    f = fonte(tam)
    y = ry0 + 120 * S
    for linha in linhas[:3]:
        d.text((cx, y), linha, font=f, fill=(28, 24, 18), anchor="mm")
        y += int(tam * 1.18)
    d.line([(cx - 70 * S, y + 8 * S), (cx + 70 * S, y + 8 * S)], fill=(138, 109, 47), width=3 * S)
    cit = (livro.get("citacao") or "")[:90]
    y += 52 * S
    for linha in quebrar("“" + cit + "”", fonte(24 * S), largura_texto, d)[:3]:
        d.text((cx, y), linha, font=fonte(24 * S), fill=(90, 78, 58), anchor="mm")
        y += 34 * S
    d.text((cx, ry1 - 42 * S), "UnLibrary · unlib.vercel.app", font=fonte(22 * S), fill=(110, 92, 60), anchor="mm")
    im.resize((1200, 630), Image.LANCZOS).save(destino, quality=88)
    return destino


def substituir(slug, arte_path):
    catalogo = json.load(open(os.path.join(SITE, "catalogo.json"), encoding="utf-8"))
    livro = next((l for l in catalogo if l["slug"] == slug), None)
    if livro is None:
        raise SystemExit("slug fora do catálogo: " + slug)
    os.makedirs(INBOX, exist_ok=True)
    guardada = os.path.join(INBOX, slug + os.path.splitext(arte_path)[1].lower())
    if os.path.abspath(arte_path) != os.path.abspath(guardada):
        shutil.copyfile(arte_path, guardada)
    capa = normalizar(guardada)
    buf = io.BytesIO()
    capa.save(buf, "JPEG", quality=92)
    capa_bytes = buf.getvalue()
    destino_capa = os.path.join(SITE, livro["capa_url"].lstrip("/"))
    open(destino_capa, "wb").write(capa_bytes)
    epub = os.path.join(SITE, livro["epub_url"].lstrip("/"))
    pdf = os.path.join(SITE, livro["pdf_url"].lstrip("/"))
    trocar_no_epub(epub, capa_bytes)
    trocar_no_pdf(pdf, capa, capa_bytes)
    og = gerar_og(livro, capa)
    print("arte guardada:", guardada)
    for caminho in (destino_capa, epub, pdf, og):
        print("atualizado:", os.path.relpath(caminho, RAIZ), os.path.getsize(caminho), "bytes")
    return livro


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    substituir(sys.argv[1], sys.argv[2])
