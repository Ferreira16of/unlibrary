#!/usr/bin/env python3
"""Capas UnLibrary v2 — capa-pôster editorial.
Papel claro, título gigante, cena específica de cada livro, citação que só ele tem.
Nada de ícone de linha sobre fundo escuro vazio (rejeitado 2026-12-21)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1600, 2400
ANTON = "/home/hatch/.fonts/Anton-Regular.ttf"
MONTS = "/home/hatch/.fonts/Montserrat-ExtraBold.ttf"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

def F(path, tam):
    return ImageFont.truetype(path, tam)

def hexc(h):
    if isinstance(h, tuple):
        return h
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# slug: papel, tinta, acento, acento2, título(linhas), citação, cena
LIVROS = {
 "dom-casmurro": dict(papel="#EFE2C4", tinta="#16241E", ac="#0C5B4A", ac2="#B23A2A",
   titulo=["DOM", "CASMURRO"], tam=330,
   cit="“olhos de cigana, oblíqua\ne dissimulada”", cena="capitu"),
 "memorias-postumas-de-bras-cubas": dict(papel="#E9DCC0", tinta="#241A10", ac="#8A5A18", ac2="#3E4A3A",
   titulo=["MEMÓRIAS", "PÓSTUMAS", "DE BRÁS CUBAS"], tam=252,
   cit="“ao verme que primeiro roeu\nas frias carnes do meu cadáver”", cena="tumulo"),
 "quincas-borba": dict(papel="#EFE5C8", tinta="#1C2A16", ac="#2F5D2A", ac2="#C08A3E",
   titulo=["QUINCAS", "BORBA"], tam=330,
   cit="“ao vencedor,\nas batatas”", cena="cao"),
 "papeis-avulsos": dict(papel="#F0E9D8", tinta="#2A1A1E", ac="#7A2230", ac2="#2E5E4E",
   titulo=["PAPÉIS", "AVULSOS"], tam=330,
   cit="O Alienista · O Espelho ·\nTeoria do Medalhão", cena="papeis"),
 "historias-sem-data": dict(papel="#EDE4CF", tinta="#1B2340", ac="#27356E", ac2="#B23A2A",
   titulo=["HISTÓRIAS", "SEM DATA"], tam=300,
   cit="A Igreja do Diabo · O Lapso ·\nCapítulo dos Chapéus", cena="calendario"),
 "os-maias": dict(papel="#EFE6D0", tinta="#14263E", ac="#1D4E7A", ac2="#C07A1E",
   titulo=["OS", "MAIAS"], tam=430,
   cit="“falhámos a vida, menino”", cena="ramalhete"),
 "o-primo-basilio": dict(papel="#F0E3CE", tinta="#33161A", ac="#8E1F2F", ac2="#C9A227",
   titulo=["O PRIMO", "BASÍLIO"], tam=320,
   cit="as cartas de Luísa\nnão deviam ter sido guardadas", cena="carta"),
 "a-cidade-e-as-serras": dict(papel="#EFE7D2", tinta="#1E2A1E", ac="#3C6E3C", ac2="#6E7A82",
   titulo=["A CIDADE", "E AS SERRAS"], tam=290,
   cit="Paris de um lado,\nTormes do outro", cena="cidade_serras"),
 "contos-eca": dict(papel="#EFE3D2", tinta="#2A1630", ac="#5B2A6E", ac2="#C9A227",
   titulo=["CONTOS"], tam=520,
   cit="Singularidades de uma\nrapariga loura", cena="loura"),
 "iracema": dict(papel="#F2E7C9", tinta="#12332A", ac="#0E6E5C", ac2="#E07B2A",
   titulo=["IRACEMA"], tam=500,
   cit="“lábios de mel” — a lenda\ndo Ceará", cena="jandaia"),
 "os-lusiadas": dict(papel="#EDE3CB", tinta="#10263E", ac="#123E63", ac2="#B23A2A",
   titulo=["OS", "LUSÍADAS"], tam=340,
   cit="“mares nunca de antes\nnavegados”", cena="caravela"),
 "o-cortico": dict(papel="#F0DFC0", tinta="#2A1B10", ac="#A63D1E", ac2="#2E6E5E",
   titulo=["O", "CORTIÇO"], tam=390,
   cit="Estalagem São Romão:\ncem casinhas em volta do pátio", cena="cortico"),
 "triste-fim-de-policarpo-quaresma": dict(papel="#EDE5C9", tinta="#1D2A18", ac="#2E6B34", ac2="#C08A1E",
   titulo=["TRISTE FIM", "DE POLICARPO", "QUARESMA"], tam=238,
   cit="o requerimento em tupi\ne as saúvas do Sossego", cena="policarpo"),
 "o-ateneu": dict(papel="#E9E2D2", tinta="#1B1E33", ac="#35406E", ac2="#C24A24",
   titulo=["O", "ATENEU"], tam=450,
   cit="Sérgio, Aristarco\ne o incêndio final", cena="ateneu"),
 "o-guarani": dict(papel="#F0E3BE", tinta="#17301F", ac="#1E6B45", ac2="#D9772A",
   titulo=["O", "GUARANI"], tam=390,
   cit="Peri, Cecília\ne o rio Paquequer", cena="guarani"),
 "helena": dict(papel="#EFE4D3", tinta="#2E1B2E", ac="#6E2A4A", ac2="#C9A227",
   titulo=["HELENA"], tam=500,
   cit="o testamento do\nconselheiro Vale", cena="helena"),
 "amor-de-perdicao": dict(papel="#EDE0C8", tinta="#241A24", ac="#7A2436", ac2="#31556E",
   titulo=["AMOR", "DE PERDIÇÃO"], tam=310,
   cit="Simão, Teresa e o navio\npara a Índia", cena="perdicao"),
 "o-crime-do-padre-amaro": dict(papel="#EAE3CF", tinta="#20241C", ac="#4A5A2E", ac2="#8E1F2F",
   titulo=["O CRIME", "DO PADRE", "AMARO"], tam=318,
   cit="Leiria, a Sé e a casa\nda S. Joaneira", cena="padre_amaro"),
 "cinco-minutos": dict(papel="#F0E6CF", tinta="#1E2A3A", ac="#31556E", ac2="#B23A2A",
   titulo=["CINCO", "MINUTOS"], tam=370,
   cit="cinco minutos de atraso,\num véu, uma carta", cena="cinco_minutos"),
 "a-reliquia": dict(papel="#EFE1C2", tinta="#2A2012", ac="#8A5A18", ac2="#7A2230",
   titulo=["A", "RELÍQUIA"], tam=390,
   cit="a coroa de espinhos\nque não era", cena="reliquia"),
 "iaia-garcia": dict(papel="#EFE6D4", tinta="#2A1E28", ac="#7A3A5E", ac2="#2E5E4E",
   titulo=["IAIÁ", "GARCIA"], tam=450,
   cit="a carta de Valéria,\n5 de outubro de 1866", cena="iaia"),
 "a-escrava-isaura": dict(papel="#EFE3C8", tinta="#2A1B18", ac="#8E3B2A", ac2="#31556E",
   titulo=["A ESCRAVA", "ISAURA"], tam=330,
   cit="a canção à janela,\nna fazenda em Campos", cena="isaura"),
}

def suave(pts, fechado=False, amostras=8):
    """Catmull-Rom -> polilinha macia."""
    if len(pts) < 3:
        return pts
    p = pts[:]
    if fechado:
        p = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        p = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i+1], p[i+2], p[i+3]
        for j in range(amostras):
            t = j / amostras; t2, t3 = t*t, t*t*t
            x = .5*((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = .5*((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x, y))
    out.append(p[-2])
    return out

def poligono(d, pts, fill, fechado=True):
    d.polygon(suave(pts, fechado), fill=fill)

def linha(d, pts, fill, largura=10, fechado=False):
    d.line(suave(pts, fechado), fill=fill, width=largura, joint="curve")

def grao(img, forca=14, semente=7):
    rnd = random.Random(semente)
    ruido = Image.effect_noise((W//2, H//2), 28).resize((W, H)).convert("L")
    # aplica como multiplicação suave
    base = img.convert("RGB")
    overlay = Image.merge("RGB", (ruido, ruido, ruido))
    return Image.blend(base, Image.blend(base, overlay, 0.5), forca/100)

def halftone(d, caixa, cor, passo=34, rmax=7):
    x0, y0, x1, y1 = caixa
    for y in range(y0, y1, passo):
        for x in range(x0 + ((y//passo) % 2) * passo//2, x1, passo):
            r = rmax * (y - y0) / max(1, (y1 - y0)) + 1.5
            d.ellipse([x-r, y-r, x+r, y+r], fill=cor)

# ---------- cenas (painel x 140..1460, y 0..980 relativo) ----------
def cena_capitu(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 420), (255, 255, 255, 46), 36, 6)
    # janela de Mata-Cavalos: arcos
    for x in (300, 620, 940):
        d.rounded_rectangle([x, 150, x+220, 980], 110, outline=(239, 226, 196, 90), width=8)
    # perfil de Capitu (silhueta papel), cabelo preso, olhando de lado
    perfil = [(880,120),(1030,190),(1090,330),(1060,470),(1115,560),(1070,600),(1090,660),
              (1030,700),(1045,790),(960,850),(900,980),(560,980),(600,760),(520,560),
              (540,330),(660,170),(780,120)]
    poligono(d, perfil, hexc(papel))
    # cabelo escuro sobre a silhueta
    cabelo = [(880,110),(1040,185),(1100,330),(1075,500),(1010,430),(990,300),(900,220),
              (760,215),(640,300),(600,470),(560,700),(520,560),(545,320),(665,165),(785,112)]
    poligono(d, cabelo, hexc(tinta))
    d.ellipse([600, 90, 760, 250], fill=hexc(tinta))  # coque
    # olho oblíquo: amêndoa + íris de lado + cílios
    olho = [(820,455),(905,415),(985,450),(905,495)]
    poligono(d, olho, (255, 252, 244))
    d.ellipse([915, 425, 970, 480], fill=hexc(tinta))
    d.ellipse([938, 438, 955, 455], fill=(255, 255, 255))
    linha(d, [(815,458),(905,412),(990,452)], hexc(tinta), 13)
    for i in range(5):
        x = 850 + i*30
        linha(d, [(x, 432 - abs(i-2)*-6), (x-14, 398)], hexc(tinta), 9)
    linha(d, [(815,392),(910,362),(985,388)], hexc(tinta), 16)  # sobrancelha
    # brinco vermelho: o detalhe
    d.ellipse([700, 600, 738, 638], fill=hexc(ac2))
    linha(d, [(719,638),(719,700)], hexc(ac2), 8)
    d.ellipse([700, 700, 738, 752], fill=hexc(ac2))
    # lábios
    linha(d, [(1048,668),(1082,676)], hexc(ac2), 12)

def cena_tumulo(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac2)
    d.ellipse([1120, 90, 1330, 300], fill=hexc(papel))  # lua
    d.ellipse([1060, 70, 1270, 280], fill=ac2)
    halftone(d, (180, 40, 1000, 380), (255, 255, 255, 60), 40, 5)
    # lápide
    d.rounded_rectangle([480, 210, 980, 900], 240, fill=hexc(papel))
    d.rounded_rectangle([545, 275, 915, 900], 180, outline=hexc(tinta), width=7)
    f = F(ANTON, 150); d.text((730, 430), "B. C.", font=f, fill=hexc(tinta), anchor="mm")
    f2 = F(SERIF_I, 62)
    d.text((730, 580), "defunto autor", font=f2, fill=hexc(tinta), anchor="mm")
    d.line([(600, 660), (860, 660)], fill=hexc(ac), width=8)
    d.text((730, 735), "1805 — 1869", font=F(MONTS, 54), fill=hexc(tinta), anchor="mm")
    # chão e capim
    d.rectangle([140, 880, 1460, 980], fill=hexc(tinta))
    for x in range(200, 1420, 46):
        linha(d, [(x, 890), (x+16, 820), (x+34, 892)], hexc(papel), 7)
    # o verme, protagonista da dedicatória
    corpo = [(300,905),(420,855),(560,900),(700,850),(850,900),(1010,855),(1160,900)]
    linha(d, corpo, hexc(ac), 64)
    linha(d, corpo, hexc("#D9A44A"), 40)
    for x, y in [(420,855),(700,850),(1010,855)]:
        d.arc([x-46, y-46, x+46, y+46], 200, 340, fill=hexc(tinta), width=8)
    d.ellipse([1135, 862, 1165, 892], fill=hexc(tinta))  # olho do verme
    # pena de escrever fincada na terra
    pena = [(1240,880),(1330,520),(1420,300),(1400,620),(1300,880)]
    poligono(d, pena, hexc(papel))
    linha(d, [(1265,880),(1405,330)], hexc(tinta), 9)

def cena_cao(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    d.ellipse([230, 90, 520, 380], fill=hexc(ac2))  # sol
    halftone(d, (700, 40, 1420, 360), (255, 255, 255, 50), 36, 6)
    d.rectangle([140, 800, 1460, 980], fill=hexc(tinta))
    # cão Quincas sentado de perfil
    cao = [(520,880),(500,640),(560,470),(470,430),(400,360),(430,290),(540,300),
           (610,210),(660,300),(760,360),(830,520),(900,700),(980,880),(760,880),
           (720,720),(640,880)]
    poligono(d, cao, hexc(papel))
    poligono(d, [(585,285),(690,340),(640,520),(545,450)], hexc(tinta))  # orelha caída
    d.ellipse([415, 345, 470, 390], fill=hexc(tinta))  # focinho
    d.ellipse([545, 345, 583, 383], fill=hexc(tinta))  # olho
    linha(d, [(880,760),(1030,830),(1120,760)], hexc(papel), 46)  # rabo
    poligono(d, [(540,470),(760,520),(745,600),(530,545)], hexc(ac2))  # coleira
    linha(d, [(640,880),(640,700)], hexc(tinta), 10)
    # monte de batatas do vencedor
    for (x, y, r) in [(1120,830,105),(1265,840,92),(1195,745,88),(1330,760,70)]:
        d.ellipse([x-r, y-r*0.78, x+r, y+r*0.78], fill=hexc(ac2))
        for dx, dy in [(-40,-18),(28,14),(2,-34)]:
            d.ellipse([x+dx-11, y+dy-8, x+dx+11, y+dy+8], fill=hexc(tinta))
    # placa HUMANITAS fincada
    d.rectangle([255, 610, 275, 900], fill=hexc(tinta))
    d.rectangle([150, 520, 560, 625], fill=hexc(papel))
    d.text((355, 572), "HUMANITAS", font=F(ANTON, 66), fill=hexc(tinta), anchor="mm")

def cena_papeis(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    # Casa Verde ao fundo
    d.rectangle([880, 330, 1400, 980], fill=ac2)
    poligono(d, [(850,340),(1140,180),(1430,340)], hexc(tinta))
    for fx in (940, 1060, 1180, 1300):
        for fy in (430, 600, 770):
            d.rectangle([fx, fy, fx+64, fy+110], fill=hexc(papel))
    d.rectangle([1105, 820, 1175, 980], fill=hexc(tinta))
    d.text((1140, 300), "CASA VERDE", font=F(MONTS, 40), fill=hexc(papel), anchor="mm")
    # papéis avulsos voando (folhas rodadas com linhas de texto)
    folhas = [(250,180,-14),(430,90,10),(300,470,8),(560,330,-8),(210,720,-6)]
    for (x, y, ang) in folhas:
        folha = Image.new("RGBA", (340, 460), (0, 0, 0, 0))
        fd = ImageDraw.Draw(folha)
        fd.rectangle([6, 6, 334, 454], fill=hexc(papel)+(255,))
        fd.rectangle([6, 6, 334, 454], outline=hexc(tinta)+(255,), width=5)
        for i in range(9):
            w = 260 if i % 3 else 190
            fd.line([(38, 70+i*40), (38+w, 70+i*40)], fill=hexc(tinta)+(170,), width=9)
        folha = folha.rotate(ang, expand=True, resample=Image.BICUBIC)
        d._image.paste(folha, (x, y), folha)
    # espelho oval do conto O Espelho, refletindo nada
    d.ellipse([700, 560, 980, 940], fill=hexc("#C9A227"))
    d.ellipse([735, 595, 945, 905], fill=hexc("#DCE8E4"))
    linha(d, [(790,860),(880,640)], (255,255,255), 26)
    linha(d, [(840,880),(915,700)], (255,255,255), 16)

def cena_calendario(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    # folha de calendário gigante, sem número nenhum
    d.rectangle([330, 110, 1270, 930], fill=hexc(papel))
    d.rectangle([330, 110, 1270, 300], fill=hexc(ac2))
    d.text((800, 205), "SEM DATA", font=F(ANTON, 110), fill=hexc(papel), anchor="mm")
    for gx in range(330, 1271, 134):
        d.line([(gx, 300), (gx, 930)], fill=hexc(tinta), width=5)
    for gy in range(300, 931, 126):
        d.line([(330, gy), (1270, gy)], fill=hexc(tinta), width=5)
    # um único dia marcado com X vermelho, sem número
    d.line([(880, 590), (1000, 700)], fill=hexc(ac2), width=26)
    d.line([(1000, 590), (880, 700)], fill=hexc(ac2), width=26)
    # argolas
    for x in (470, 800, 1130):
        d.ellipse([x-34, 60, x+34, 150], outline=hexc(tinta), width=16)
    # chapéu do Capítulo dos Chapéus pendurado no canto
    d.ellipse([1080, 760, 1460, 850], fill=hexc(tinta))
    poligono(d, [(1160,790),(1180,610),(1360,610),(1380,790)], hexc(tinta))
    d.rectangle([1172, 730, 1368, 782], fill=hexc(ac2))

def cena_ramalhete(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    # azulejos ao fundo
    for x in range(140, 1460, 132):
        for y in range(0, 980, 132):
            d.rectangle([x, y, x+132, y+132], outline=(255,255,255,36), width=3)
            d.ellipse([x+46, y+46, x+86, y+86], outline=(255,255,255,36), width=3)
    # fachada do Ramalhete
    d.rectangle([380, 240, 1220, 980], fill=hexc(papel))
    poligono(d, [(340,250),(800,90),(1260,250)], hexc(tinta))
    d.rectangle([740, 130, 860, 250], fill=hexc(papel))  # trapeira
    d.rectangle([775, 165, 825, 240], fill=hexc(ac2))
    for fy in (330, 540, 750):
        for fx in (450, 640, 830, 1020):
            acesa = (fx == 830 and fy == 540)
            d.rectangle([fx, fy, fx+110, fy+160], fill=hexc(ac2) if acesa else hexc(tinta))
            d.line([(fx+55, fy), (fx+55, fy+160)], fill=hexc(papel), width=6)
            # varanda
            for bx in range(fx-14, fx+125, 24):
                d.line([(bx, fy+160), (bx, fy+205)], fill=hexc(tinta), width=7)
            d.line([(fx-18, fy+205), (fx+128, fy+205)], fill=hexc(tinta), width=9)
    d.rectangle([745, 830, 855, 980], fill=hexc(tinta))  # porta
    d.ellipse([820, 895, 842, 917], fill=hexc(ac2))
    # carruagem / candeeiro de Lisboa
    d.line([(250, 980), (250, 560)], fill=hexc(tinta), width=16)
    d.polygon([(205,560),(295,560),(272,450),(228,450)], fill=hexc(ac2))
    d.ellipse([222, 470, 278, 540], fill=(255, 240, 200))
    linha(d, [(1350,980),(1350,560)], hexc(tinta), 16)
    d.polygon([(1305,560),(1395,560),(1372,450),(1328,450)], fill=hexc(ac2))
    d.ellipse([1322, 470, 1378, 540], fill=(255, 240, 200))

def cena_carta(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 340), (255, 255, 255, 44), 36, 6)
    # carta saindo do envelope
    d.rectangle([420, 90, 1180, 620], fill=hexc(papel))
    for i in range(7):
        w = 620 if i % 3 else 440
        d.line([(490, 190+i*58), (490+w, 190+i*58)], fill=hexc(tinta), width=11)
    d.text((490, 130), "Luísa", font=F(SERIF_BI, 74), fill=hexc(ac), anchor="lm")
    # envelope
    d.rectangle([280, 520, 1320, 960], fill=hexc("#E4D2AE"))
    poligono(d, [(280,520),(800,820),(1320,520)], hexc("#D8BF92"))
    linha(d, [(280,960),(680,700)], hexc(tinta), 7)
    linha(d, [(1320,960),(920,700)], hexc(tinta), 7)
    d.rectangle([280, 520, 1320, 960], outline=hexc(tinta), width=8)
    # selo de lacre partido ao meio
    d.pieslice([680, 640, 920, 880], 100, 265, fill=hexc(ac))
    d.pieslice([700, 660, 940, 900], -80, 80, fill=hexc("#6E1624"))
    d.text((800, 765), "B", font=F(SERIF_B, 110), fill=hexc(papel), anchor="mm")

def cena_cidade_serras(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    # metade Paris cinzenta, metade Tormes verde, corte diagonal
    d.rectangle([140, 0, 1460, 980], fill=ac2)
    poligono(d, [(880,0),(1460,0),(1460,980),(560,980)], hexc(ac))
    d.ellipse([1080, 90, 1300, 310], fill=hexc("#E9B44C"))  # sol das serras
    # telhados de Paris + torre
    for (x, h) in [(170,300),(300,420),(440,340),(560,470)]:
        d.rectangle([x, 980-h, x+150, 980], fill=hexc(tinta))
        poligono(d, [(x-8,980-h),(x+75,880-h),(x+158,980-h)], hexc("#3A444C"))
        for wy in range(980-h+70, 940, 90):
            d.rectangle([x+34, wy, x+66, wy+44], fill=hexc("#E9D9A8"))
            d.rectangle([x+88, wy, x+120, wy+44], fill=hexc("#E9D9A8"))
    torre = [(700,980),(745,430),(765,300),(785,430),(830,980),(790,980),(765,760),(740,980)]
    poligono(d, torre, hexc(tinta))
    d.line([(718, 700), (812, 700)], fill=hexc(tinta), width=22)
    # serras em camadas
    poligono(d, [(560,980),(860,520),(1040,760),(1220,470),(1460,760),(1460,980)], hexc("#2C5230"))
    poligono(d, [(700,980),(1010,650),(1220,840),(1460,640),(1460,980)], hexc("#1E3D24"))
    # casa de Tormes branca no vale
    d.rectangle([1050, 800, 1250, 940], fill=hexc(papel))
    poligono(d, [(1025,805),(1150,720),(1275,805)], hexc("#8E3B2A"))
    d.rectangle([1122, 862, 1178, 940], fill=hexc(tinta))
    d.rectangle([1075, 835, 1110, 875], fill=hexc("#E9B44C"))
    d.rectangle([1195, 835, 1230, 875], fill=hexc("#E9B44C"))
    # pinheiros
    for (x, y, s) in [(900,900,150),(1330,920,180),(820,940,110)]:
        poligono(d, [(x,y-s),(x-s*0.42,y),(x+s*0.42,y)], hexc("#142B18"))
        d.rectangle([x-9, y, x+9, y+40], fill=hexc(tinta))

def cena_loura(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 400), (255, 255, 255, 44), 36, 6)
    # cabelo louro: massa ondulada
    massa = [(210,60),(760,60),(820,300),(700,520),(820,760),(680,980),(240,980),
             (330,760),(200,540),(320,320)]
    poligono(d, massa, hexc("#D9AE4A"))
    for i, desloc in enumerate(range(0, 520, 86)):
        pts = [(300+desloc+90*math.sin(y/160+i), y) for y in range(70, 980, 40)]
        linha(d, pts, hexc(ac2) if i % 2 else hexc("#B98A2E"), 26)
    # rosto de perfil sobre o cabelo
    rosto = [(980,180),(1120,260),(1160,420),(1120,540),(1170,610),(1120,650),(1140,710),
             (1080,760),(1060,860),(940,920),(900,700),(860,460),(880,280)]
    poligono(d, rosto, hexc("#F3DFC4"))
    linha(d, [(1000,470),(1060,445),(1110,468)], hexc(tinta), 12)  # olho fechado
    linha(d, [(995,405),(1070,382),(1115,400)], hexc("#8A5A18"), 15)
    linha(d, [(1095,712),(1132,720)], hexc("#B23A2A"), 13)
    d.ellipse([960, 620, 1000, 662], fill=hexc(ac2))  # brinco
    # leque aberto
    for ang in range(-70, 75, 18):
        x = 1240 + 300*math.sin(math.radians(ang)); y = 960 - 300*math.cos(math.radians(ang))
        linha(d, [(1240,960),(x,y)], hexc(papel), 20)
    d.arc([940, 660, 1540, 1260], 200, 340, fill=hexc(papel), width=22)

def cena_jandaia(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=hexc("#F0C46B"))
    d.ellipse([950, 60, 1300, 410], fill=hexc(ac2))  # sol do Ceará
    # rio / mar ao fundo
    poligono(d, [(140,760),(520,690),(900,770),(1460,700),(1460,980),(140,980)], hexc(ac))
    for i in range(4):
        pts = [(x, 800+i*48+22*math.sin(x/130+i)) for x in range(180, 1440, 30)]
        linha(d, pts, (255,255,255,150), 9)
    # carnaúba inclinada
    tronco = [(330,980),(430,620),(560,300),(640,120)]
    linha(d, tronco, hexc("#6E4A26"), 54)
    for ang in range(-175, 5, 20):
        x = 640 + 520*math.cos(math.radians(ang)); y = 210 + 330*math.sin(math.radians(ang))
        linha(d, [(640,210),((640+x)/2, y-110),(x,y+170)], hexc(ac), 34)
    # jandaia pousada: corpo verde, cabeça, bico, cauda longa
    poligono(d, [(700,430),(850,330),(960,420),(900,600),(760,640),(680,540)], hexc("#1E8A4C"))
    d.ellipse([880, 270, 1030, 420], fill=hexc("#27A35C"))
    poligono(d, [(1010,320),(1130,370),(1015,420)], hexc("#E8DCC0"))  # bico
    d.ellipse([955, 325, 992, 362], fill=hexc(tinta))
    poligono(d, [(760,600),(640,940),(720,950),(850,640)], hexc("#14663A"))  # cauda
    poligono(d, [(740,460),(880,430),(860,600),(750,590)], hexc("#E9B44C"))  # asa
    linha(d, [(800,640),(800,700)], hexc(tinta), 14)
    linha(d, [(860,630),(870,695)], hexc(tinta), 14)
    # gota de mel
    poligono(d, [(1180,560),(1255,700),(1180,790),(1105,700)], hexc("#D98E1B"))
    d.ellipse([1145, 690, 1185, 740], fill=(255,255,255,170))

def cena_caravela(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 360), (255, 255, 255, 52), 38, 5)
    d.ellipse([240, 80, 430, 270], fill=hexc(papel))  # lua
    # Adamastor: rochedo com rosto de perfil à direita
    rocha = [(1460,980),(1460,240),(1330,300),(1280,430),(1330,520),(1260,600),
             (1310,700),(1240,820),(1280,980)]
    poligono(d, rocha, hexc("#0A1E33"))
    d.ellipse([1315, 430, 1352, 467], fill=hexc(papel))  # olho do gigante
    linha(d, [(1270,640),(1330,660)], hexc(papel), 10)
    # caravela
    linha(d, [(700,180),(700,760)], hexc(tinta), 26)   # mastro grande
    linha(d, [(420,300),(420,760)], hexc(tinta), 20)
    linha(d, [(980,320),(980,740)], hexc(tinta), 20)
    # velas enfunadas com cruz de Cristo
    for (mx, topo, larg, alt) in [(700,210,300,460),(425,330,210,350),(975,350,195,320)]:
        vela = [(mx,topo),(mx+larg,topo+alt*0.55),(mx+30,topo+alt),(mx-larg*0.42,topo+alt*0.62)]
        poligono(d, vela, hexc(papel))
        linha(d, [(mx,topo),(mx+larg,topo+alt*0.55),(mx+30,topo+alt)], hexc(tinta), 8)
        cxv, cyv = mx+larg*0.16, topo+alt*0.52
        d.rectangle([cxv-24, cyv-100, cxv+24, cyv+100], fill=hexc(ac2))
        d.rectangle([cxv-78, cyv-24, cxv+78, cyv+24], fill=hexc(ac2))
    linha(d, [(700,180),(420,300)], hexc(tinta), 7)
    linha(d, [(700,180),(980,320)], hexc(tinta), 7)
    d.polygon([(700,180),(830,215),(700,255)], fill=hexc(ac2))  # bandeira
    # casco
    casco = [(300,740),(1150,740),(1020,920),(470,920)]
    poligono(d, casco, hexc("#5A3A20"))
    d.rectangle([300, 740, 1150, 792], fill=hexc(ac2))
    for x in range(430, 1060, 105):
        d.ellipse([x, 822, x+46, 868], fill=hexc("#E9B44C"))
    # mar revolto
    for i in range(4):
        pts = [(x, 905+i*26+20*math.sin(x/110+i*1.7)) for x in range(140, 1470, 28)]
        linha(d, pts, (255,255,255,190), 13)

def cabelo_perfil(d, cx, cy, cor):
    # massa atrás + arco sobre o crânio + coque: sem aba de boné
    poligono(d, [(cx-185,cy-120),(cx-70,cy-20),(cx-95,cy+430),(cx-265,cy+430),(cx-270,cy+40)], cor)
    d.arc([cx-215,cy-245,cx+215,cy+245], 175, 360, fill=cor, width=105)
    d.ellipse([cx-300,cy-215,cx-150,cy-65], fill=cor)

def perfil_com_cabelo(d, pts, cor_cabelo, cor_pele):
    cabelo=[(x-82,y-28) for x,y in pts]
    poligono(d, cabelo, cor_cabelo)
    xs=[x for x,y in pts]; ys=[y for x,y in pts]
    poligono(d, pts, cor_pele)

def cena_cortico(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=hexc("#E8B26A"))
    d.ellipse([1120, 55, 1360, 295], fill=hexc("#F4D58A"))
    # fileiras de casinhas apertadas em volta do pátio
    for fila, (y, h, cor) in enumerate([(250, 330, "#8E3B2A"), (430, 380, "#A63D1E"), (620, 360, "#7A2E1C")]):
        for i in range(6):
            x = 150 + i*218 - fila*28
            d.rectangle([x, y, x+196, y+h], fill=hexc(cor))
            poligono(d, [(x-12,y),(x+98,y-72),(x+208,y)], hexc(tinta))
            d.rectangle([x+28, y+70, x+82, y+150], fill=hexc(papel))
            d.rectangle([x+118, y+70, x+168, y+210], fill=hexc(tinta))
            d.line([(x+55,y+70),(x+55,y+150)], fill=hexc(tinta), width=6)
    d.rectangle([140, 850, 1460, 980], fill=hexc("#5A3A20"))
    # varais cruzando o pátio
    for (y, cor) in [(190, papel), (330, "#F4E7CE"), (500, "#DCE8E4")]:
        linha(d, [(170,y),(800,y+90),(1430,y-20)], hexc(tinta), 7)
        for x in range(300, 1320, 190):
            yy = y + 38 - abs(x-800)//18
            d.rectangle([x, yy, x+92, yy+128], fill=hexc(cor) if isinstance(cor, str) else cor)
            d.rectangle([x, yy, x+92, yy+18], fill=hexc(ac2))
    # placa da estalagem e fila de latas na torneira
    d.rectangle([470, 690, 1130, 800], fill=hexc(papel))
    d.rectangle([470, 690, 1130, 800], outline=hexc(tinta), width=8)
    d.text((800, 745), "ESTALAGEM SÃO ROMÃO", font=F(ANTON, 62), fill=hexc(tinta), anchor="mm")
    d.line([(300,760),(300,900)], fill=hexc(tinta), width=18)
    d.line([(300,760),(390,760)], fill=hexc(tinta), width=18)
    for x in (350, 470, 590):
        d.rectangle([x, 875, x+82, 965], fill=hexc(ac2))
        d.arc([x+8, 835, x+74, 895], 180, 360, fill=hexc(tinta), width=8)

def cena_policarpo(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 330), (255,255,255,46), 38, 6)
    d.rectangle([140, 820, 1460, 980], fill=hexc("#20351F"))
    # requerimento gigante pedindo o tupi como língua oficial
    folha = Image.new("RGBA", (720, 860), (0,0,0,0)); fd = ImageDraw.Draw(folha)
    fd.rectangle([8,8,712,852], fill=hexc(papel)+(255,))
    fd.rectangle([8,8,712,852], outline=hexc(tinta)+(255,), width=7)
    fd.text((360,92), "REQUERIMENTO", font=F(ANTON, 74), fill=hexc(tinta), anchor="mm")
    fd.line([(70,155),(650,155)], fill=hexc(ac2), width=10)
    for i, txt in enumerate(["língua oficial:", "TUPI-GUARANI", "", "Policarpo Quaresma"]):
        fd.text((360,245+i*92), txt, font=F(SERIF_I, 58) if i != 1 else F(ANTON, 76),
                fill=hexc(ac) if i == 1 else hexc(tinta), anchor="mm")
    fd.ellipse([520,650,660,790], outline=hexc(ac2), width=12)
    fd.text((590,720), "P.Q.", font=F(ANTON, 54), fill=hexc(ac2), anchor="mm")
    folha = folha.rotate(5, expand=True, resample=Image.BICUBIC)
    d._image.paste(folha, (205, 55), folha)
    # viola do major encostada no papel
    d.ellipse([1010,520,1300,850], fill=hexc("#8A5A2A"))
    d.ellipse([1080,430,1260,650], fill=hexc("#8A5A2A"))
    d.ellipse([1120,560,1215,655], fill=hexc(tinta))
    linha(d, [(1170,470),(1390,170)], hexc("#5A3A20"), 58)
    d.rectangle([1355,105,1435,205], fill=hexc(tinta))
    for dx in (-18,0,18):
        linha(d, [(1167+dx,830),(1385+dx//2,190)], hexc(papel), 4)
    # saúvas marchando com folhas: o Sossego devorado
    for i in range(7):
        x = 250 + i*165; y = 905 - (i % 2)*38
        d.ellipse([x,y,x+58,y+42], fill=hexc(tinta))
        d.ellipse([x+48,y+4,x+92,y+38], fill=hexc(tinta))
        poligono(d, [(x+62,y-8),(x+130,y-92),(x+148,y-6)], hexc("#57A65A"))
        for dx in (12,30,48):
            linha(d, [(x+dx,y+38),(x+dx-18,y+72)], hexc(tinta), 7)
            linha(d, [(x+dx,y+38),(x+dx+24,y+72)], hexc(tinta), 7)

def cena_ateneu(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 320), (255,255,255,44), 38, 6)
    # fachada do internato
    d.rectangle([330, 300, 1270, 980], fill=hexc(papel))
    d.polygon([(285,310),(800,120),(1315,310)], fill=hexc(tinta))
    d.rectangle([520, 330, 1080, 430], fill=hexc(tinta))
    d.text((800, 380), "ATENEU", font=F(ANTON, 82), fill=hexc(papel), anchor="mm")
    for fy in (500, 690):
        for fx in (410, 590, 770, 950, 1130):
            d.rectangle([fx, fy, fx+92, fy+132], fill=hexc(tinta))
            d.line([(fx+46,fy),(fx+46,fy+132)], fill=hexc(papel), width=6)
    d.rectangle([745, 815, 855, 980], fill=hexc(tinta))
    # sombra enorme de Aristarco sobre a fachada
    sombra = [(1010,980),(1030,620),(980,430),(1040,300),(1130,350),(1120,560),(1200,980)]
    poligono(d, sombra, (27,30,51,150))
    d.ellipse([1005,215,1135,360], fill=(27,30,51,150))
    # chamas comendo a ala esquerda
    for (x,y,s) in [(390,760,210),(500,700,280),(610,790,190),(455,590,170)]:
        poligono(d, [(x,y),(x+s*0.35,y-s),(x+s*0.62,y-s*0.45),(x+s,y)], hexc(ac2))
        poligono(d, [(x+s*0.22,y),(x+s*0.45,y-s*0.62),(x+s*0.72,y)], hexc("#E9A13B"))
    # Sérgio pequeno, de mala, diante do portão
    d.ellipse([205,650,275,725], fill=hexc("#F3DFC4"))
    poligono(d, [(205,725),(275,725),(292,900),(188,900)], hexc(tinta))
    d.rectangle([292,820,405,925], fill=hexc("#8A5A2A"))
    d.rectangle([292,820,405,925], outline=hexc(tinta), width=7)
    linha(d, [(275,770),(330,820)], hexc(tinta), 18)

def cena_guarani(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=hexc("#F0C46B"))
    d.ellipse([1040,60,1340,360], fill=hexc(ac2))
    # mata fechada em camadas
    poligono(d, [(140,980),(140,430),(430,300),(700,470),(980,330),(1460,520),(1460,980)], hexc("#2C6E45"))
    poligono(d, [(140,980),(140,650),(520,520),(900,680),(1460,590),(1460,980)], hexc(ac))
    # rio Paquequer cortando a cena
    poligono(d, [(140,980),(620,760),(980,830),(1460,720),(1460,980)], hexc("#2E7E8E"))
    for i in range(3):
        pts=[(x,880+i*42+18*math.sin(x/120+i)) for x in range(200,1440,32)]
        linha(d, pts, (255,255,255,165), 10)
    # palmeira de Cecília
    linha(d, [(1120,900),(1080,560),(1140,300)], hexc("#6E4A26"), 48)
    for ang in range(-175, 10, 22):
        x=1140+430*math.cos(math.radians(ang)); y=330+260*math.sin(math.radians(ang))
        linha(d, [(1140,330),((1140+x)/2,y-90),(x,y+150)], hexc("#1E6B45"), 32)
    # Peri de arco erguido, silhueta
    d.ellipse([455,300,545,395], fill=hexc("#7A4A2A"))
    poligono(d, [(462,390),(548,390),(570,640),(440,640)], hexc("#7A4A2A"))
    linha(d, [(485,635),(455,900)], hexc("#7A4A2A"), 52)
    linha(d, [(535,635),(590,900)], hexc("#7A4A2A"), 52)
    d.rectangle([438,600,572,655], fill=hexc("#C24A24"))
    linha(d, [(520,455),(760,360)], hexc("#7A4A2A"), 42)
    linha(d, [(485,470),(690,505)], hexc("#7A4A2A"), 42)
    d.arc([650,150,1010,760], 285, 75, fill=hexc(tinta), width=24)
    linha(d, [(800,205),(800,705)], hexc(papel), 6)
    linha(d, [(560,455),(980,455)], hexc(tinta), 12)
    poligono(d, [(980,455),(905,425),(905,485)], hexc(tinta))
    for dx in (-45,0,45):
        linha(d, [(500+dx,320),(485+dx,180)], hexc("#C24A24"), 18)

def cena_helena(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 340), (255,255,255,44), 38, 6)
    # casa do Andaraí ao fundo
    d.rectangle([900,430,1400,980], fill=hexc("#3A2036"))
    poligono(d, [(865,440),(1150,300),(1435,440)], hexc(tinta))
    for fx in (965,1085,1205,1325):
        for fy in (520,700):
            d.rectangle([fx,fy,fx+64,fy+105], fill=hexc("#E9D9A8"))
    # testamento aberto, o nome no centro
    folha = Image.new("RGBA", (780, 820), (0,0,0,0)); fd = ImageDraw.Draw(folha)
    fd.rectangle([8,8,772,812], fill=hexc(papel)+(255,))
    fd.rectangle([8,8,772,812], outline=hexc(tinta)+(255,), width=7)
    fd.text((390,105), "TESTAMENTO", font=F(ANTON, 76), fill=hexc(tinta), anchor="mm")
    fd.line([(80,175),(700,175)], fill=hexc(ac2), width=9)
    for i in range(4):
        fd.line([(90,255+i*62),(90+(560 if i%2 else 430),255+i*62)], fill=hexc(tinta)+(165,), width=10)
    fd.text((390,560), "HELENA", font=F(SERIF_BI, 104), fill=hexc(ac), anchor="mm")
    fd.ellipse([565,635,705,775], fill=hexc(ac2))
    fd.text((635,705), "V", font=F(SERIF_B, 74), fill=hexc(papel), anchor="mm")
    folha = folha.rotate(-4, expand=True, resample=Image.BICUBIC)
    d._image.paste(folha, (145, 55), folha)
    # perfil de Helena sobre o documento
    perfil=[(1080,120),(1220,190),(1270,340),(1240,470),(1290,555),(1245,600),(1265,665),(1205,705),(1220,800),(1120,870),(1080,980),(820,980),(860,740),(790,520),(820,300),(930,165)]
    perfil_com_cabelo(d, perfil, hexc(tinta), hexc("#F3DFC4"))
    linha(d, [(1115,455),(1185,428),(1240,452)], hexc(tinta), 12)
    d.ellipse([1182,430,1215,462], fill=hexc(tinta))
    linha(d, [(1220,668),(1258,676)], hexc(ac2), 12)

def cena_perdicao(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac2)
    d.ellipse([235,75,455,295], fill=hexc(papel))
    # convento: janela gradeada com Teresa atrás das grades
    d.rectangle([250,180,820,980], fill=hexc("#24384A"))
    d.rounded_rectangle([390,300,690,760], 145, fill=hexc("#E9D9A8"))
    perfil=[(535,365),(625,420),(650,540),(620,640),(660,700),(600,760),(470,760),(455,540),(475,420)]
    poligono(d, perfil, hexc("#F3DFC4"))
    cabelo=[(535,358),(630,418),(655,545),(610,500),(600,420),(520,400),(465,470),(455,540),(478,415)]
    poligono(d, cabelo, hexc(tinta))
    for x in range(425, 700, 55):
        d.line([(x,300),(x,760)], fill=hexc(tinta), width=17)
    d.line([(390,530),(690,530)], fill=hexc(tinta), width=17)
    # cartas caindo entre os dois
    for (x,y,ang) in [(790,300,-12),(900,500,9),(760,690,-7)]:
        carta=Image.new("RGBA",(250,165),(0,0,0,0)); cd=ImageDraw.Draw(carta)
        cd.rectangle([5,5,245,160], fill=hexc(papel)+(255,))
        cd.polygon([(5,5),(125,95),(245,5)], fill=hexc("#E4D2AE")+(255,))
        cd.rectangle([5,5,245,160], outline=hexc(tinta)+(255,), width=5)
        carta=carta.rotate(ang,expand=True,resample=Image.BICUBIC)
        d._image.paste(carta,(x,y),carta)
    # navio do degredo para a Índia
    poligono(d, [(1010,820),(1400,820),(1320,940),(1080,940)], hexc("#5A3A20"))
    linha(d, [(1205,820),(1205,360)], hexc(tinta), 22)
    poligono(d, [(1205,380),(1385,560),(1215,690)], hexc(papel))
    poligono(d, [(1195,430),(1045,590),(1190,700)], hexc("#E4D2AE"))
    d.polygon([(1205,360),(1315,395),(1205,435)], fill=hexc(ac))
    for i in range(3):
        pts=[(x,925+i*24+14*math.sin(x/105+i)) for x in range(900,1465,30)]
        linha(d, pts, (255,255,255,175), 11)

def cena_padre_amaro(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=hexc("#D8D2B8"))
    d.ellipse([1080,60,1320,300], fill=hexc("#E9C46B"))
    # Sé de Leiria dominando a praça
    d.rectangle([300,430,760,980], fill=hexc(papel))
    d.polygon([(260,440),(530,300),(800,440)], fill=hexc("#6E4A2A"))
    d.rectangle([455,120,605,470], fill=hexc(papel))
    poligono(d, [(430,130),(530,20),(630,130)], hexc(tinta))
    d.rounded_rectangle([492,205,568,345], 36, fill=hexc(tinta))
    d.ellipse([505,250,555,320], fill=hexc(ac2))  # sino
    d.line([(530,55),(530,120)], fill=hexc(tinta), width=12)
    d.line([(500,82),(560,82)], fill=hexc(tinta), width=12)
    d.rounded_rectangle([470,690,590,980], 58, fill=hexc(tinta))
    for fx in (355,650):
        d.rounded_rectangle([fx,540,fx+78,700], 38, fill=hexc(ac))
    # casa da S. Joaneira, janela acesa de Amélia
    d.rectangle([900,500,1400,980], fill=hexc("#E4D2AE"))
    d.polygon([(865,510),(1150,365),(1435,510)], fill=hexc("#8E3B2A"))
    d.rectangle([1035,585,1235,800], fill=hexc("#F0C46B"))
    d.line([(1135,585),(1135,800)], fill=hexc(tinta), width=10)
    perfil=[(1110,625),(1175,660),(1190,735),(1135,800),(1060,800),(1055,690)]
    poligono(d, perfil, hexc("#7A2436"))
    d.rectangle([1095,835,1205,980], fill=hexc(tinta))
    # padre de batina atravessando entre a Sé e a casa
    d.ellipse([795,560,870,640], fill=hexc("#F3DFC4"))
    poligono(d, [(790,640),(875,640),(905,980),(760,980)], hexc(tinta))
    d.polygon([(805,645),(860,645),(832,760)], fill=hexc(papel))
    linha(d, [(800,700),(705,820)], hexc(tinta), 34)
    linha(d, [(865,700),(955,800)], hexc(tinta), 34)

def cena_cinco_minutos(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 330), (255,255,255,44), 38, 6)
    # relógio marcando o atraso: ponteiro dos minutos no cinco
    d.ellipse([230,90,760,620], fill=hexc(papel))
    d.ellipse([230,90,760,620], outline=hexc(tinta), width=18)
    for ang in range(0,360,30):
        x1=495+215*math.sin(math.radians(ang)); y1=355-215*math.cos(math.radians(ang))
        x2=495+245*math.sin(math.radians(ang)); y2=355-245*math.cos(math.radians(ang))
        d.line([(x1,y1),(x2,y2)], fill=hexc(tinta), width=13)
    linha(d, [(495,355),(495,190)], hexc(tinta), 24)          # hora
    linha(d, [(495,355),(665,270)], hexc(ac2), 24)            # cinco minutos
    d.ellipse([468,328,522,382], fill=hexc(ac2))
    d.text((495,690), "5 MIN", font=F(ANTON, 92), fill=hexc(papel), anchor="mm")
    # ônibus de tração animal com a moça de véu à janela
    d.rectangle([760,430,1420,800], fill=hexc("#7A2436"))
    d.rectangle([760,430,1420,505], fill=hexc(tinta))
    for fx in (800,960,1120,1280):
        d.rectangle([fx,545,fx+118,700], fill=hexc("#E9D9A8"))
    # véu sobre o rosto na janela do meio
    d.ellipse([985,565,1095,690], fill=hexc("#F3DFC4"))
    poligono(d, [(970,545),(1110,545),(1135,720),(945,720)], (255,252,244,150))
    for x in range(975,1110,27):
        linha(d, [(x,550),(x-8,715)], (255,255,255,190), 5)
    for cx in (900,1280):
        d.ellipse([cx-105,760,cx+105,970], outline=hexc(tinta), width=26)
        for ang in range(0,360,45):
            d.line([(cx,865),(cx+92*math.cos(math.radians(ang)),865+92*math.sin(math.radians(ang)))], fill=hexc(tinta), width=13)
        d.ellipse([cx-28,837,cx+28,893], fill=hexc(ac2))
    d.rectangle([140,930,1460,980], fill=hexc(tinta))
    # a carta que fica
    carta=Image.new("RGBA",(300,200),(0,0,0,0)); cd=ImageDraw.Draw(carta)
    cd.rectangle([5,5,295,195], fill=hexc(papel)+(255,))
    cd.polygon([(5,5),(150,112),(295,5)], fill=hexc("#E4D2AE")+(255,))
    cd.rectangle([5,5,295,195], outline=hexc(tinta)+(255,), width=6)
    cd.ellipse([122,82,178,138], fill=hexc(ac2))
    carta=carta.rotate(-10,expand=True,resample=Image.BICUBIC)
    d._image.paste(carta,(300,735),carta)

def cena_reliquia(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=hexc("#E8C98A"))
    d.ellipse([220,60,500,340], fill=hexc("#F4D58A"))
    # Jerusalém ao fundo: cúpulas e minarete
    for (x,w,h) in [(180,300,300),(520,360,380),(940,320,330),(1240,260,280)]:
        d.rectangle([x,980-h,x+w,980], fill=hexc("#C9A35E"))
        d.pieslice([x+20,980-h-150,x+w-20,980-h+90],180,360,fill=hexc("#8A6A34"))
    d.rectangle([815,300,875,980], fill=hexc("#C9A35E"))
    poligono(d, [(795,310),(845,180),(895,310)], hexc("#8A6A34"))
    # relicário aberto com a coroa de espinhos
    d.rectangle([430,520,1170,930], fill=hexc("#5A3A20"))
    d.rectangle([430,520,1170,930], outline=hexc(tinta), width=10)
    d.polygon([(430,520),(1170,520),(1040,300),(560,300)], fill=hexc("#6E4A26"))
    d.rectangle([485,575,1115,875], fill=hexc("#7A1F2B"))
    # coroa: aro de galhos entrelaçados com espinhos
    d.ellipse([585,600,1015,820], outline=hexc("#3E4A2A"), width=34)
    d.ellipse([610,625,990,795], outline=hexc("#5A6B34"), width=18)
    for ang in range(0,360,18):
        cx=800+215*math.cos(math.radians(ang)); cy=710+110*math.sin(math.radians(ang))
        x2=800+285*math.cos(math.radians(ang)); y2=710+165*math.sin(math.radians(ang))
        linha(d, [(cx,cy),(x2,y2)], hexc("#3E4A2A"), 13)
    d.rectangle([735,845,865,905], fill=hexc(ac2))
    d.line([(800,858),(800,892)], fill=hexc(papel), width=9)
    d.line([(783,875),(817,875)], fill=hexc(papel), width=9)
    # camelo da caravana, pequeno, à direita
    corpo=[(1210,760),(1330,720),(1420,760),(1400,850),(1240,850)]
    poligono(d, corpo, hexc("#A97A3E"))
    linha(d, [(1395,760),(1460,620)], hexc("#A97A3E"), 44)
    d.ellipse([1425,575,1495,640], fill=hexc("#A97A3E"))
    for x in (1255,1365):
        linha(d, [(x,845),(x-12,960)], hexc("#A97A3E"), 30)

def cena_iaia(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=ac)
    halftone(d, (180, 40, 1420, 330), (255,255,255,44), 38, 6)
    # morro de Santa Teresa: casarão e ladeira
    poligono(d, [(140,980),(900,560),(1460,760),(1460,980)], hexc(ac2))
    d.rectangle([980,300,1390,700], fill=hexc(papel))
    poligono(d, [(945,310),(1185,180),(1425,310)], hexc(tinta))
    for fx in (1025,1145,1265):
        for fy in (380,530):
            d.rectangle([fx,fy,fx+72,fy+105], fill=hexc(tinta))
    d.rectangle([1140,600,1230,700], fill=hexc(tinta))
    # a carta de Valéria, datada, em primeiro plano
    folha=Image.new("RGBA",(700,800),(0,0,0,0)); fd=ImageDraw.Draw(folha)
    fd.rectangle([8,8,692,792], fill=hexc(papel)+(255,))
    fd.rectangle([8,8,692,792], outline=hexc(tinta)+(255,), width=7)
    fd.text((70,80), "5 de outubro de 1866", font=F(SERIF_I, 54), fill=hexc(ac), anchor="lm")
    fd.text((70,180), "Sr. Luiz Garcia —", font=F(SERIF_BI, 58), fill=hexc(tinta), anchor="lm")
    for i in range(6):
        fd.line([(70,285+i*66),(70+(520 if i%3 else 390),285+i*66)], fill=hexc(tinta)+(165,), width=10)
    fd.text((620,720), "VALERIA", font=F(SERIF_BI, 56), fill=hexc(ac), anchor="rm")
    folha=folha.rotate(-5,expand=True,resample=Image.BICUBIC)
    d._image.paste(folha,(150,65),folha)
    # Iaiá de perfil, onze anos, cabelo solto
    perfil=[(1090,180),(1220,250),(1265,395),(1235,520),(1280,600),(1235,645),(1255,710),(1200,750),(1210,845),(1120,910),(1080,980),(870,980),(905,760),(845,545),(875,330),(970,215)]
    perfil_com_cabelo(d, perfil, hexc(tinta), hexc("#F3DFC4"))
    linha(d, [(1120,500),(1185,475),(1235,498)], hexc(tinta), 12)
    d.ellipse([1182,478,1213,508], fill=hexc(tinta))
    linha(d, [(1212,712),(1248,720)], hexc(ac2), 12)
    d.ellipse([1030,640,1070,682], fill=hexc("#C9A227"))

def cena_isaura(d, c):
    ac, ac2, tinta, papel = c["ac"], c["ac2"], c["tinta"], c["papel"]
    d.rectangle([140, 0, 1460, 980], fill=hexc("#EFD9A8"))
    d.ellipse([1080,55,1340,315], fill=hexc("#F4C46B"))
    # fazenda em Campos e o Paraíba ao fundo
    poligono(d, [(140,980),(140,760),(1460,660),(1460,980)], hexc("#7A9A4E"))
    poligono(d, [(140,980),(700,820),(1460,900),(1460,980)], hexc(ac2))
    for i in range(2):
        pts=[(x,915+i*36+14*math.sin(x/120+i)) for x in range(180,1440,32)]
        linha(d, pts, (255,255,255,160), 9)
    d.rectangle([1010,430,1400,760], fill=hexc(papel))
    d.polygon([(975,440),(1205,320),(1435,440)], fill=hexc("#8E3B2A"))
    for fx in (1055,1165,1275):
        d.rectangle([fx,510,fx+64,625], fill=hexc(tinta))
    d.rectangle([1170,640,1245,760], fill=hexc(tinta))
    # janela grande com Isaura cantando
    d.rectangle([250,150,820,850], fill=hexc("#5A3A20"))
    d.rectangle([300,200,770,800], fill=hexc("#F7E8C8"))
    d.line([(535,200),(535,800)], fill=hexc("#5A3A20"), width=16)
    d.line([(300,500),(770,500)], fill=hexc("#5A3A20"), width=16)
    perfil=[(560,300),(680,365),(715,500),(685,615),(730,680),(675,725),(690,800),(330,800),(360,600),(400,420),(470,330)]
    perfil_com_cabelo(d, perfil, hexc("#3A2418"), hexc("#F3DFC4"))
    linha(d, [(600,520),(660,498),(700,520)], hexc(tinta), 11)
    d.ellipse([655,500,685,530], fill=hexc(tinta))
    linha(d, [(672,688),(708,696)], hexc(ac), 12)
    # notas da canção saindo pela janela
    for (x,y,s) in [(860,300,1.0),(980,210,0.8),(900,470,0.7)]:
        d.ellipse([x,y,x+58*s,y+42*s], fill=hexc(tinta))
        linha(d, [(x+52*s,y+8),(x+52*s,y-95*s)], hexc(tinta), int(11*s))
        poligono(d, [(x+52*s,y-95*s),(x+105*s,y-70*s),(x+52*s,y-35*s)], hexc(ac))
    # piano embaixo da janela
    d.rectangle([300,800,900,905], fill=hexc(tinta))
    for i in range(14):
        x=320+i*40
        d.rectangle([x,815,x+34,895], fill=hexc(papel))
    for i in range(10):
        x=348+i*56
        d.rectangle([x,815,x+24,862], fill=hexc(tinta))

CENAS = {k: v for k, v in list(globals().items()) if k.startswith("cena_")}

def texto_espacado(d, xy, texto, fonte, fill, espacamento=10, anchor="l"):
    larguras = [d.textlength(ch, font=fonte) for ch in texto]
    total = sum(larguras) + espacamento * (len(texto) - 1)
    x, y = xy
    if anchor == "r":
        x -= total
    elif anchor == "c":
        x -= total / 2
    for ch, w in zip(texto, larguras):
        d.text((x, y), ch, font=fonte, fill=fill, anchor="lm")
        x += w + espacamento
    return total

def gerar_v2(slug, titulo, autor, ano, caminho):
    c = LIVROS[slug]
    papel, tinta, ac = hexc(c["papel"]), hexc(c["tinta"]), hexc(c["ac"])
    img = Image.new("RGB", (W, H), papel)
    d = ImageDraw.Draw(img, "RGBA")
    M = 140
    # barra de coleção no topo
    d.rectangle([0, 0, W, 34], fill=ac)
    # autor + ano
    texto_espacado(d, (M, 150), autor.upper(), F(MONTS, 56), tinta, 8)
    if ano:
        texto_espacado(d, (W-M, 150), str(ano), F(MONTS, 56), ac, 6, anchor="r")
    d.rectangle([M, 205, W-M, 213], fill=tinta)
    # título gigante à esquerda
    tam = c["tam"]
    while tam > 120 and max(d.textlength(l, font=F(ANTON, tam)) for l in c["titulo"]) > W - 2*M:
        tam -= 10
    while tam > 120 and tam * 0.98 * len(c["titulo"]) > 720:
        tam -= 10
    altura_titulo = tam * 0.98 * len(c["titulo"])
    y = 250 + max(0, (720 - altura_titulo) / 2)
    for i, linha_t in enumerate(c["titulo"]):
        cor = tinta if i % 2 == 0 else ac
        if len(c["titulo"]) == 1:
            cor = tinta
        d.text((M-6, y), linha_t, font=F(ANTON, tam), fill=cor, anchor="la")
        y += int(tam * 0.98)
    painel_y = 1050
    # cena em painel próprio
    cena_img = Image.new("RGB", (W, 980), papel)
    cd = ImageDraw.Draw(cena_img, "RGBA")
    cd._image = cena_img
    CENAS["cena_" + c["cena"]](cd, {k: (hexc(v) if isinstance(v, str) and v.startswith("#") else v)
                                    for k, v in c.items()})
    altura_painel = 1960 - painel_y
    cena_img = cena_img.crop((0, 35, W, 35 + altura_painel))
    img.paste(cena_img, (0, painel_y))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, painel_y, W, painel_y+10], fill=tinta)
    d.rectangle([0, 1960, W, 1970], fill=tinta)
    # citação + coleção
    cit_linhas = c["cit"].split("\n")
    cy = 2015
    for lt in cit_linhas:
        d.text((M, cy), lt, font=F(SERIF_I, 66), fill=tinta, anchor="la")
        cy += 84
    texto_espacado(d, (M, 2290), "UNLIBRARY", F(MONTS, 52), tinta, 10)
    texto_espacado(d, (W-M, 2290), "PORTUGUÊS DE HOJE", F(MONTS, 44), ac, 6, anchor="r")
    img = grao(img, 10, semente=hash(slug) % 999)
    img.save(caminho, quality=94)
    return caminho

# ---------- v3: padrão de um motivo só (pesquisa 2026-12-21) ----------
# Referências de linguagem (sem cópia): Penguin Clothbound Classics
# (um ícone do livro repetido, máx. duas cores, tipografia clássica),
# Todavia/Itaú Cultural Machado (tipografia dos originais, cor por gênero),
# Antofágica/Ubu/Carambaia (clássico como objeto, fresta contemporânea).
# Decisão: fundo saturado profundo, motivo específico repetido em tom
# claro tipo dourado de encadernação, rótulo creme com título serifado.
# Nada de cena literal desenhada (rejeitada: feia, estranha, cara de IA).

SERIF_D = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF_DR = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Regular.ttf"

# slug: fundo, motivo(cor clara), motivo2, tipo de motivo
V3 = {
 "dom-casmurro": ("#0E3B33", "#D9C58A", "olho"),
 "memorias-postumas-de-bras-cubas": ("#2B2118", "#C8A15C", "borboleta"),
 "quincas-borba": ("#27401F", "#D9C58A", "pata"),
 "papeis-avulsos": ("#4A1F28", "#E3C9A0", "folha"),
 "historias-sem-data": ("#1E2A52", "#C9D2E8", "calendario"),
 "os-maias": ("#173A5E", "#D9C58A", "azulejo"),
 "o-primo-basilio": ("#5E1F2B", "#E8D9B0", "envelope"),
 "a-cidade-e-as-serras": ("#23402E", "#D9C58A", "serra"),
 "contos-eca": ("#3D2447", "#E3C9A0", "leque"),
 "iracema": ("#0F4A3E", "#EBCB8B", "palma"),
 "os-lusiadas": ("#102E4A", "#D9C58A", "cruz"),
 "o-cortico": ("#6E2F18", "#EBCB8B", "telhado"),
 "triste-fim-de-policarpo-quaresma": ("#2E4A22", "#E3D9A0", "sauva"),
 "o-ateneu": ("#23294D", "#D9C58A", "coluna"),
 "o-guarani": ("#1C4A2E", "#EBCB8B", "arco"),
 "helena": ("#47223C", "#E3C9A0", "chave"),
 "amor-de-perdicao": ("#33223E", "#D9C58A", "grades"),
 "o-crime-do-padre-amaro": ("#37401F", "#E8D9B0", "arcojanela"),
 "cinco-minutos": ("#1F3A52", "#EBCB8B", "relogio"),
 "a-reliquia": ("#4A3418", "#E3C9A0", "coroa"),
 "iaia-garcia": ("#52263E", "#E8D9B0", "pena"),
 "a-escrava-isaura": ("#5E2A1E", "#EBCB8B", "nota"),
}

def _motivo(tipo, cor, cor2, tam=240):
    """Um motivo desenhado em tile transparente, traço de encadernação."""
    t = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    c = tam // 2; w = max(6, tam // 30)
    if tipo == "olho":  # olhos de ressaca: amêndoa + íris de lado + onda
        pts = [(c-98, c), (c-42, c-48), (c+42, c-48), (c+98, c), (c+42, c+44), (c-42, c+44)]
        d.line(suave(pts, True), fill=cor, width=w, joint="curve")
        d.ellipse([c+14, c-30, c+72, c+30], outline=cor, width=w-1)
        d.ellipse([c+34, c-11, c+54, c+11], fill=cor)
        onda = [(c-90+ i*18, c+88+14*math.sin(i/1.6)) for i in range(11)]
        d.line(suave(onda), fill=cor2, width=w-2, joint="curve")
    elif tipo == "borboleta":  # a borboleta preta do Brás Cubas
        for s in (-1, 1):
            sup = [(c+s*6, c-34), (c+s*58, c-92), (c+s*98, c-72), (c+s*86, c-8), (c+s*34, c+8), (c+s*6, c-4)]
            inf = [(c+s*6, c+12), (c+s*52, c+10), (c+s*80, c+44), (c+s*58, c+88), (c+s*16, c+72)]
            d.line(suave(sup, True), fill=cor, width=w-1, joint="curve")
            d.line(suave(inf, True), fill=cor, width=w-1, joint="curve")
            d.line(suave([(c, c-62), (c+s*34, c-96), (c+s*66, c-104)]), fill=cor, width=w-3, joint="curve")
            d.ellipse([c+s*66-7, c-111, c+s*66+7, c-97], fill=cor)
        d.line([(c, c-68), (c, c+88)], fill=cor, width=w+2)
        d.ellipse([c-14, c-92, c+14, c-64], fill=cor)
    elif tipo == "pata":  # o cão Quincas
        cheio = cor[:3] + (112,)
        almofada = [(c-54, c+34), (c-30, c+2), (c+30, c+2), (c+54, c+34), (c+38, c+82), (c-38, c+82)]
        d.polygon(suave(almofada, True), fill=cheio)
        d.line(suave(almofada, True), fill=cor, width=w-1, joint="curve")
        for dx, dy, rx, ry in [(-82,-30,24,34),(-29,-58,26,38),(29,-58,26,38),(82,-30,24,34)]:
            d.ellipse([c+dx-rx, c+dy-ry, c+dx+rx, c+dy+ry], fill=cheio, outline=cor, width=w-1)
    elif tipo == "folha":
        d.rectangle([c-62, c-92, c+62, c+92], outline=cor, width=w)
        for i in range(5):
            y = c-52+i*30
            d.line([(c-38, y), (c+38-(24 if i%2 else 0), y)], fill=cor2, width=w-4)
    elif tipo == "calendario":  # folha sem número, um dia marcado
        d.rectangle([c-82, c-78, c+82, c+92], outline=cor, width=w)
        d.line([(c-82, c-34), (c+82, c-34)], fill=cor, width=w)
        for dx in (-46, 46):
            d.line([(c+dx, c-104), (c+dx, c-56)], fill=cor, width=w)
        for gx in (-28, 28):
            d.line([(c+gx, c-34), (c+gx, c+92)], fill=cor2, width=w-5)
        for gy in (8, 50):
            d.line([(c-82, c+gy), (c+82, c+gy)], fill=cor2, width=w-5)
        d.line([(c+38, c+20), (c+70, c+52)], fill=cor, width=w-1)
        d.line([(c+70, c+20), (c+38, c+52)], fill=cor, width=w-1)
    elif tipo == "azulejo":
        d.rectangle([c-88, c-88, c+88, c+88], outline=cor, width=w-2)
        d.polygon([(c, c-88), (c+88, c), (c, c+88), (c-88, c)], outline=cor, width=w-2)
        d.ellipse([c-30, c-30, c+30, c+30], outline=cor2, width=w-2)
        for dx, dy in [(-88,-88),(88,-88),(-88,88),(88,88)]:
            d.ellipse([c+dx-13, c+dy-13, c+dx+13, c+dy+13], fill=cor)
    elif tipo == "envelope":
        d.rectangle([c-98, c-64, c+98, c+72], outline=cor, width=w)
        d.line([(c-98, c-64), (c, c+22), (c+98, c-64)], fill=cor, width=w, joint="curve")
        d.ellipse([c-24, c-2, c+24, c+46], outline=cor2, width=w-2)
    elif tipo == "serra":
        d.line([(c-104, c+72), (c-40, c-58), (c+6, c+6), (c+52, c-84), (c+104, c+72)], fill=cor, width=w, joint="curve")
        d.line([(c-104, c+96), (c+104, c+96)], fill=cor2, width=w-3)
        d.ellipse([c+62, c-104, c+96, c-70], outline=cor2, width=w-3)
    elif tipo == "leque":
        for ang in range(-66, 70, 22):
            x = c + 104*math.sin(math.radians(ang)); y = c+78 - 104*math.cos(math.radians(ang))
            d.line([(c, c+78), (x, y)], fill=cor, width=w-3)
        d.arc([c-104, c-26, c+104, c+182], 196, 344, fill=cor, width=w-1)
        d.ellipse([c-14, c+62, c+14, c+94], fill=cor2)
    elif tipo == "palma":
        d.line([(c, c+104), (c, c-70)], fill=cor, width=w)
        for s in (-1, 1):
            for i in range(4):
                y = c-58+i*38
                d.line(suave([(c, y), (c+s*60, y-40), (c+s*104, y+18)]), fill=cor, width=w-3, joint="curve")
    elif tipo == "cruz":  # cruz de Cristo das velas + onda
        d.rectangle([c-13, c-94, c+13, c+56], fill=cor)
        d.rectangle([c-58, c-56, c+58, c-30], fill=cor)
        onda = [(c-96+i*19, c+88+13*math.sin(i/1.5)) for i in range(11)]
        d.line(suave(onda), fill=cor2, width=w-2, joint="curve")
    elif tipo == "telhado":
        for dx in (-74, 0, 74):
            d.line([(c+dx-46, c-4), (c+dx, c-58), (c+dx+46, c-4)], fill=cor, width=w-1, joint="curve")
            d.rectangle([c+dx-34, c-4, c+dx+34, c+72], outline=cor, width=w-3)
            d.rectangle([c+dx-11, c+24, c+dx+11, c+72], outline=cor2, width=w-4)
    elif tipo == "sauva":
        cheio = cor[:3] + (104,)
        for caixa in ([c-86, c-14, c-20, c+32], [c-26, c-24, c+32, c+26], [c+30, c-32, c+86, c+18]):
            d.ellipse(caixa, fill=cheio, outline=cor, width=w-2)
        folha = [(c+54, c-28), (c+104, c-104), (c+122, c-20), (c+82, c+2)]
        d.line(suave(folha, True), fill=cor2, width=w-2, joint="curve")
        d.line([(c+58, c-24), (c+108, c-96)], fill=cor2, width=w-4)
        for dx in (-62, -2, 52):
            d.line(suave([(c+dx, c+24), (c+dx-14, c+52), (c+dx-28, c+76)]), fill=cor, width=w-3, joint="curve")
            d.line(suave([(c+dx, c+24), (c+dx+16, c+52), (c+dx+30, c+76)]), fill=cor, width=w-3, joint="curve")
        d.line(suave([(c+78, c-28), (c+98, c-52), (c+114, c-62)]), fill=cor, width=w-4, joint="curve")
    elif tipo == "coluna":
        d.rectangle([c-70, c-104, c+70, c-78], fill=cor)
        d.rectangle([c-54, c-78, c+54, c-58], outline=cor, width=w-2)
        for dx in (-36, -12, 12, 36):
            d.line([(c+dx, c-50), (c+dx, c+72)], fill=cor, width=w-3)
        d.rectangle([c-70, c+80, c+70, c+104], fill=cor)
    elif tipo == "arco":
        d.arc([c-30, c-112, c+150, c+112], 100, 260, fill=cor, width=w)
        d.line([(c-14, c-108), (c-14, c+108)], fill=cor2, width=w-4)
        d.line([(c-78, c), (c+72, c)], fill=cor, width=w-2)
        d.polygon([(c+72, c), (c+28, c-22), (c+28, c+22)], fill=cor)
        for dy in (-26, 0, 26):
            d.line([(c-78, c), (c-112, c+dy)], fill=cor2, width=w-3)
    elif tipo == "chave":
        d.ellipse([c-90, c-50, c-10, c+30], outline=cor, width=w)
        d.line([(c-12, c-10), (c+104, c-10)], fill=cor, width=w)
        d.line([(c+62, c-10), (c+62, c+34)], fill=cor, width=w)
        d.line([(c+100, c-10), (c+100, c+48)], fill=cor, width=w)
    elif tipo == "grades":
        for dx in (-72, -36, 0, 36, 72):
            d.line([(c+dx, c-100), (c+dx, c+100)], fill=cor, width=w-3)
        d.line([(c-92, c-56), (c+92, c-56)], fill=cor2, width=w-4)
        d.line([(c-92, c+56), (c+92, c+56)], fill=cor2, width=w-4)
        d.ellipse([c-17, c-17, c+17, c+17], outline=cor, width=w-3)
    elif tipo == "arcojanela":
        d.rounded_rectangle([c-62, c-104, c+62, c+104], 62, outline=cor, width=w)
        d.line([(c, c-104), (c, c+104)], fill=cor2, width=w-4)
        d.line([(c-62, c-6), (c+62, c-6)], fill=cor2, width=w-4)
        d.ellipse([c-17, c-72, c+17, c-38], outline=cor, width=w-3)
    elif tipo == "relogio":
        d.ellipse([c-96, c-96, c+96, c+96], outline=cor, width=w)
        for ang in range(0, 360, 30):
            x1 = c+74*math.sin(math.radians(ang)); y1 = c-74*math.cos(math.radians(ang))
            x2 = c+88*math.sin(math.radians(ang)); y2 = c-88*math.cos(math.radians(ang))
            d.line([(x1, y1), (x2, y2)], fill=cor2, width=w-4)
        d.line([(c, c), (c, c-58)], fill=cor, width=w-2)
        d.line([(c, c), (c+52, c-30)], fill=cor, width=w-2)
        d.ellipse([c-11, c-11, c+11, c+11], fill=cor)
    elif tipo == "coroa":
        d.ellipse([c-100, c-54, c+100, c+54], outline=cor, width=w)
        d.ellipse([c-82, c-40, c+82, c+40], outline=cor2, width=w-4)
        for ang in range(0, 360, 20):
            x1 = c+100*math.cos(math.radians(ang)); y1 = c+54*math.sin(math.radians(ang))
            x2 = c+118*math.cos(math.radians(ang)); y2 = c+70*math.sin(math.radians(ang))
            d.line([(x1, y1), (x2, y2)], fill=cor, width=w-4)
    elif tipo == "pena":
        pts = [(c-70, c+104), (c-34, c-6), (c+62, c-104), (c+86, c-16), (c+4, c+74)]
        d.line(suave(pts, True), fill=cor, width=w-1, joint="curve")
        d.line([(c-70, c+104), (c+62, c-104)], fill=cor2, width=w-3)
        for i in range(5):
            fr = i / 4
            bx, by = c-44+fr*92, c+72-fr*150
            d.line([(bx, by), (bx+52-fr*18, by-34)], fill=cor, width=w-5)
            d.line([(bx, by), (bx-34+fr*10, by-26)], fill=cor, width=w-5)
    elif tipo == "nota":
        d.ellipse([c-68, c+36, c-8, c+82], fill=cor)
        d.ellipse([c+32, c+16, c+92, c+62], fill=cor)
        d.line([(c-14, c+54), (c-14, c-80)], fill=cor, width=w-2)
        d.line([(c+86, c+34), (c+86, c-100)], fill=cor, width=w-2)
        d.polygon([(c-20, c-80), (c+92, c-100), (c+92, c-62), (c-20, c-42)], fill=cor)
    return t

def gerar_v3(slug, titulo, autor, ano, caminho):
    fundo, claro, tipo = V3[slug]
    fundo_c, claro_c = hexc(fundo), hexc(claro)
    img = Image.new("RGB", (W, H), fundo_c)
    # padrão refinado: motivo menor, mais respiro, contraste calibrado,
    # recortado dentro da moldura pra borda ficar limpa
    tile = _motivo(tipo, claro_c + (188,), claro_c + (128,), 250)
    tile = tile.filter(ImageFilter.GaussianBlur(0.45)).resize((240, 240), Image.LANCZOS)
    padrao = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # grade simétrica em torno do centro, fileiras desencontradas
    for fila, cy in enumerate(range(300, H, 300)):
        centros = (200, 500, 800, 1100, 1400) if fila % 2 else (350, 650, 950, 1250)
        for cx in centros:
            padrao.paste(tile, (cx - 120, cy - 120), tile)
    mascara = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mascara).rectangle([96, 96, W - 96, H - 96], fill=255)
    padrao.putalpha(Image.composite(padrao.getchannel("A"), Image.new("L", (W, H), 0), mascara))
    img.paste(padrao, (0, 0), padrao)
    d = ImageDraw.Draw(img, "RGBA")
    # moldura dupla fina
    d.rectangle([56, 56, W-56, H-56], outline=claro_c + (200,), width=4)
    d.rectangle([78, 78, W-78, H-78], outline=claro_c + (110,), width=2)
    # rótulo creme central
    creme = hexc("#F3EAD3"); tinta = hexc("#211A12")
    lx0, lx1 = 230, W-230
    # título: linhas do sistema anterior, caixa alta serifada
    linhas = [l.title() if len(l) > 2 else ("Os" if l == "OS" else l) for l in LIVROS[slug]["titulo"]]
    linhas = [l.replace("De ", "de ").replace("E As", "e as").replace("Do ", "do ").replace("Sem ", "sem ") for l in linhas]
    tam = 168
    while tam > 84 and max(d.textlength(l, font=F(SERIF_D, tam)) for l in linhas) > (lx1-lx0-170):
        tam -= 8
    alt_titulo = int(tam * 1.14 * len(linhas))
    cit = LIVROS[slug]["cit"].split("\n")
    alt_rotulo = 300 + alt_titulo + 96 + len(cit)*72 + 120
    ly0 = (H - alt_rotulo)//2; ly1 = ly0 + alt_rotulo
    d.rectangle([lx0+14, ly0+16, lx1+14, ly1+16], fill=(0, 0, 0, 90))
    d.rectangle([lx0, ly0, lx1, ly1], fill=creme)
    d.rectangle([lx0+22, ly0+22, lx1-22, ly1-22], outline=fundo_c, width=3)
    cy = ly0 + 118
    texto_espacado(d, (W//2, cy), autor.upper(), F(MONTS, 47), fundo_c, 7, anchor="c")
    cy += 74
    d.line([(W//2-120, cy), (W//2+120, cy)], fill=fundo_c, width=4)
    d.ellipse([W//2-11, cy-11, W//2+11, cy+11], fill=creme, outline=fundo_c, width=4)
    cy += 56
    for l in linhas:
        d.text((W//2, cy + tam//2), l, font=F(SERIF_D, tam), fill=tinta, anchor="mm")
        cy += int(tam * 1.14)
    cy += 34
    for lt in cit:
        d.text((W//2, cy), lt, font=F(SERIF_I, 57), fill=hexc("#4A3B28"), anchor="ma")
        cy += 72
    if ano:
        texto_espacado(d, (W//2, ly1-78), str(ano), F(MONTS, 44), fundo_c, 8, anchor="c")
    img = grao(img, 9, semente=hash(slug) % 999)
    img.save(caminho, quality=94)
    return caminho

def gerar(slug, titulo, autor, ano, caminho):
    return gerar_v3(slug, titulo, autor, ano, caminho)

if __name__ == "__main__":
    import sys
    saida = sys.argv[1] if len(sys.argv) > 1 else "/tmp/capas-v2"
    os.makedirs(saida, exist_ok=True)
    dados = {
      "dom-casmurro": ("Dom Casmurro", "Machado de Assis", 1899),
      "memorias-postumas-de-bras-cubas": ("Memórias póstumas de Brás Cubas", "Machado de Assis", 1881),
      "quincas-borba": ("Quincas Borba", "Machado de Assis", 1891),
      "papeis-avulsos": ("Papéis avulsos", "Machado de Assis", 1882),
      "historias-sem-data": ("Histórias sem data", "Machado de Assis", 1884),
      "os-maias": ("Os Maias", "Eça de Queiroz", 1888),
      "o-primo-basilio": ("O primo Basílio", "Eça de Queiroz", 1878),
      "a-cidade-e-as-serras": ("A cidade e as serras", "Eça de Queiroz", 1901),
      "contos-eca": ("Contos", "Eça de Queiroz", None),
      "iracema": ("Iracema", "José de Alencar", 1865),
      "os-lusiadas": ("Os Lusíadas", "Luís de Camões", 1572),
      "o-cortico": ("O Cortiço", "Aluísio Azevedo", 1890),
      "triste-fim-de-policarpo-quaresma": ("Triste Fim de Policarpo Quaresma", "Lima Barreto", 1915),
      "o-ateneu": ("O Ateneu", "Raul Pompeia", 1888),
      "o-guarani": ("O Guarani", "José de Alencar", 1857),
      "helena": ("Helena", "Machado de Assis", 1876),
      "amor-de-perdicao": ("Amor de Perdição", "Camilo Castelo Branco", 1862),
      "o-crime-do-padre-amaro": ("O Crime do Padre Amaro", "Eça de Queiroz", 1875),
      "cinco-minutos": ("Cinco Minutos", "José de Alencar", 1856),
      "a-reliquia": ("A Relíquia", "Eça de Queiroz", 1887),
      "iaia-garcia": ("Iaiá Garcia", "Machado de Assis", 1878),
      "a-escrava-isaura": ("A Escrava Isaura", "Bernardo Guimarães", 1875),
    }
    for slug, (t, a, ano) in dados.items():
        gerar(slug, t, a, ano, os.path.join(saida, slug + "-capa.jpg"))
        print(slug)

