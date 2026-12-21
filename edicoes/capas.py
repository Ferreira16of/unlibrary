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

def gerar(slug, titulo, autor, ano, caminho):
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
    }
    for slug, (t, a, ano) in dados.items():
        gerar(slug, t, a, ano, os.path.join(saida, slug + "-capa.jpg"))
        print(slug)
