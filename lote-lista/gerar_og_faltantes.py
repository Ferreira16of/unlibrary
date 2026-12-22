#!/usr/bin/env python3
"""OG 1200x630 por livro: capa inteira sem cortar + rótulo da casa."""
import json, os, glob
from PIL import Image, ImageDraw, ImageFont
BASE=os.path.dirname(os.path.abspath(__file__)); SITE=os.path.join(BASE,"..","site")
def fonte(tam):
    for p in glob.glob('/usr/share/fonts/**/DejaVuSerif-Bold.ttf',recursive=True):
        return ImageFont.truetype(p,tam)
    return ImageFont.load_default()
def quebrar(texto,f,largura,d):
    linhas=[]; atual=""
    for palavra in texto.split():
        teste=(atual+" "+palavra).strip()
        if d.textlength(teste,font=f)<=largura: atual=teste
        else:
            if atual: linhas.append(atual)
            atual=palavra
    if atual: linhas.append(atual)
    return linhas
cat=json.load(open(os.path.join(SITE,"catalogo.json"),encoding="utf-8"))
os.makedirs(os.path.join(SITE,"og"),exist_ok=True)
for l in [x for x in cat if not os.path.exists(os.path.join(SITE,"og",x["slug"]+".jpg"))]:
    destino=os.path.join(SITE,"og",l["slug"]+".jpg")
    capa_path=os.path.join(SITE,l["capa_url"].lstrip("/"))
    capa=Image.open(capa_path).convert("RGB")
    fundo_cor=capa.resize((1,1)).getpixel((0,0))
    S=2; W,H=1200*S,630*S
    im=Image.new("RGB",(W,H),fundo_cor); d=ImageDraw.Draw(im)
    m=28*S
    d.rectangle([m,m,W-m,H-m],outline=(244,239,228),width=3*S)
    d.rectangle([m+12*S,m+12*S,W-m-12*S,H-m-12*S],outline=(244,239,228),width=2*S)
    # capa inteira à esquerda, sem cortar
    altura=H-110*S; largura=int(altura*2/3)
    capa_r=capa.resize((largura,altura),Image.LANCZOS)
    x0,y0=64*S,55*S
    d.rectangle([x0-6*S,y0-6*S,x0+largura+6*S,y0+altura+6*S],fill=(244,239,228))
    im.paste(capa_r,(x0,y0))
    # rótulo creme à direita
    rx0=x0+largura+56*S; rx1=W-64*S; ry0,ry1=90*S,H-90*S
    d.rectangle([rx0,ry0,rx1,ry1],fill=(244,239,228))
    cx=(rx0+rx1)//2; largura_texto=rx1-rx0-70*S
    d.text((cx,ry0+52*S),l["autor"].upper(),font=fonte(21*S),fill=(110,92,60),anchor="mm")
    tam=54*S
    while tam>26*S:
        linhas=quebrar(l["titulo"],fonte(tam),largura_texto,d)
        if len(linhas)<=3: break
        tam-=4*S
    f=fonte(tam); y=ry0+120*S
    for linha in linhas[:3]:
        d.text((cx,y),linha,font=f,fill=(28,24,18),anchor="mm"); y+=int(tam*1.18)
    d.line([(cx-70*S,y+8*S),(cx+70*S,y+8*S)],fill=(138,109,47),width=3*S)
    cit=(l.get("citacao") or "")[:90]
    y+=52*S
    for linha in quebrar("“"+cit+"”",fonte(24*S),largura_texto,d)[:3]:
        d.text((cx,y),linha,font=fonte(24*S),fill=(90,78,58),anchor="mm"); y+=34*S
    d.text((cx,ry1-42*S),"UnLibrary · pra ler sem travar",font=fonte(22*S),fill=(110,92,60),anchor="mm")
    im.resize((1200,630),Image.LANCZOS).save(destino,quality=88)
print(len(cat),"OGs geradas")
