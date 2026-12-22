#!/usr/bin/env python3
"""Monta Via Láctea e outros poemas: poemas de Olavo Bilac (domínio público)
reunidos num livro só. Fonte interna de edição apenas."""
import urllib.request, urllib.parse, json, re, sys, time, os, unicodedata
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, ".."))
from fetch_pt import fetch_pagina, api

def links(title):
    d = api({"action":"parse","page":title,"prop":"wikitext","format":"json"})
    wt = d["parse"]["wikitext"]["*"]
    out=[]
    for m in re.finditer(r"\[\[([^\]|#]+)(?:\|([^\]]+))?\]\]", wt):
        alvo, rotulo = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        if alvo.startswith(("Autor:","Categoria:")): continue
        out.append((alvo, rotulo))
    return out

def limpar(txt, titulo):
    linhas=[l.rstrip() for l in txt.split("\n") if l.strip().lower()!="olavo bilac"]
    txt="\n".join(linhas)
    txt=re.sub(r"\n{3,}","\n\n",txt).strip()
    partes=txt.split("\n\n",1)
    if len(partes)>1 and partes[0].strip().lower().strip("# ")==titulo.lower():
        txt=partes[1]
    return txt.strip()

def wikitexto(alvo):
    d=api({"action":"parse","page":alvo,"prop":"wikitext","format":"json","redirects":1})
    if "parse" not in d: return ""
    wt=d["parse"]["wikitext"]["*"]
    for _ in range(3):
        wt=re.sub(r"\{\{[^{}]*\}\}","",wt)
    wt=re.sub(r"<ref[^>]*>.*?</ref>","",wt,flags=re.S)
    wt=re.sub(r"</?poem[^>]*>","\n",wt)
    wt=re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]",r"\1",wt)
    wt=re.sub(r"\[\[([^\]]+)\]\]",r"\1",wt)
    wt=re.sub(r"'{2,3}","",wt)
    wt=re.sub(r"<[^>]+>","",wt)
    wt=wt.replace("&nbsp;"," ").replace("&amp;","&")
    wt=re.sub(r"^=+\s*(.+?)\s*=+$",r"\n\1\n",wt,flags=re.M)
    linhas=[l.strip() for l in wt.split("\n")]
    out=[]
    for l in linhas:
        if l.startswith("Categoria:"): continue
        if not l and (not out or not out[-1]): continue
        out.append(l)
    while out and not out[-1]: out.pop()
    nao_vazias=[l for l in out if l]
    if len(nao_vazias)>=8 and len(out)-len(nao_vazias) >= len(nao_vazias)*0.7:
        if len(nao_vazias)==14:
            grupos=[nao_vazias[:4],nao_vazias[4:8],nao_vazias[8:11],nao_vazias[11:]]
        else:
            grupos=[nao_vazias[i:i+4] for i in range(0,len(nao_vazias),4)]
        return "\n\n".join("\n".join(g) for g in grupos)
    return "\n".join(out).strip()

faltando=[]
def poemas_de_paginas(paginas):
    res=[]
    for alvo, rotulo in paginas:
        bruto=wikitexto(alvo)
        if len(bruto.split())<15: bruto=fetch_pagina(alvo)
        txt=limpar(bruto, rotulo)
        if len(txt.split())<15:
            faltando.append((alvo, len(txt.split()))); print("CURTO/FALTA", alvo, len(txt.split())); continue
        res.append((rotulo, txt)); print("ok", rotulo, len(txt.split()))
        time.sleep(0.05)
    return res

secoes=[]

txt=wikitexto("Via Láctea")
partes=re.split(r"\n([IVXL]+)\n", "\n"+txt+"\n")
sonetos=[]
for i in range(1,len(partes),2):
    linhas=[l.strip() for l in partes[i+1].split("\n") if l.strip()]
    grupos=[linhas[:4],linhas[4:8],linhas[8:11],linhas[11:]] if len(linhas)==14 else [linhas]
    sonetos.append((f"Via Láctea — {partes[i]}", "\n\n".join("\n".join(g) for g in grupos)))
print("via lactea sonetos", len(sonetos))
secoes.append(("Via Láctea", "Os trinta e cinco sonetos de 1888 em que Bilac canta um amor imenso com o céu como medida. É aqui que mora o soneto das estrelas que só quem ama consegue ouvir.", sonetos))

pano=[("Profissão de Fé","Profissão de Fé")]+links("Panóplias")
secoes.append(("Panóplias","A galeria de cenas de outras épocas que abre as Poesias de 1888: Roma antiga, a Ilíada, a morte de Tapir e o credo do poeta que trabalha o verso como escultura.", poemas_de_paginas(pano)))

poemas=poemas_de_paginas(links("Sarças de Fogo"))
abyssus="""Bela e traidora! Beijas e assassinas...
Quem te vê não tem forças que te oponha:
Ama-te, e dorme no teu seio, e sonha,
E, quando acorda, acorda feito em ruínas...

Seduzes, e convidas, e fascinas,
Como o abismo que, pérfido, a medonha
Fauce apresenta flórida e risonha,
Tapetada de rosas e boninas.

O viajor, vendo as flores, fatigado,
Foge o sol, e, deixando a estrada poenta,
Avança incauto... Súbito, esbroado,

Falta-lhe o solo aos pés: recua e corre,
Vacila e grita, luta e se ensanguenta,
E rola, e tomba, e se espedaça, e morre..."""
idx=[i for i,(t,_) in enumerate(poemas) if "Bodas" in t][0]
poemas.insert(idx+1, ("Abyssus", abyssus))
secoes.append(("Sarças de Fogo","A parte do corpo e do desejo das Poesias: Frineia diante dos juízes, Satânia ao meio-dia e dois sonetos de separação que o Brasil decorou, No Cárcere e Nel Mezzo del Camin...", poemas))

alma=open(os.path.join(BASE,"alma-fonte.txt"),"rb").read().decode("latin1").replace("\r","")
titulos_alma=["A avenida das lágrimas","Inania verba","Midsummer's night's dream","Mater","Incontentado","Sonho","Primavera","Dormindo","Noturno","Virgens mortas","O cavaleiro pobre","Ida","Noite de inverno","Vanitas","Tercetos","In extremis","A alvorada do Amor","Vita nuova","Manhã de verão","Dentro da noite","Campo-santo","Desterro","Romeu e Julieta","Vinha de Nabot","Sacrilégio","Estâncias","Pecador","Rei destronado","Só","A um violinista","Em uma tarde de outono","Baladas românticas","Velha página","Vilfredo","Tédio","Requiescat","Surdina","Última página"]
def norm(s): return unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower().strip()
linhas=alma.split("\n"); pos=[]; busca=0
for t in titulos_alma:
    achou=None
    for i in range(busca,len(linhas)):
        if norm(linhas[i])==norm(t): achou=i; break
    if achou is None:
        print("ALMA FALTA",t); faltando.append((t,0)); continue
    pos.append((t,achou)); busca=achou+1
poemas_alma=[]
for j,(t,i) in enumerate(pos):
    fim=pos[j+1][1] if j+1<len(pos) else len(linhas)
    corpo="\n".join(linhas[i+1:fim]).strip()
    corpo=re.sub(r"\n{3,}","\n\n",corpo)
    corpo=corpo.replace("� vinha","Ó vinha").replace("�","ó")
    poemas_alma.append((t[0].upper()+t[1:], corpo))
    print("alma ok",t,len(corpo.split()))
secoes.append(("Alma Inquieta","Os poemas que a edição de 1902 acrescentou: a palavra que não alcança o pensamento, a saudade, o tédio e a morte imaginada em plena primavera.", poemas_alma))

ordem=["Primeira migração","Os fenícios","Israel","Alexandre","César","Os bárbaros","As Cruzadas","As Índias","O Brasil","O Voador","O Pólo","A Morte (Olavo Bilac)","A missão de Purna","Sagres"]
rotulos={"A Morte (Olavo Bilac)":"A Morte","O Pólo":"O Polo"}
viagens=[(o, rotulos.get(o,o)) for o in ordem]
secoes.append(("As Viagens","A história da humanidade em sonetos e poemas de fôlego: dos fenícios e de Alexandre ao Brasil, ao Voador de Bartolomeu de Gusmão e a Sagres.", poemas_de_paginas(viagens)))

secoes.append(("O Caçador de Esmeraldas","O poema longo que fecha as Poesias de 1902: Fernão Dias e a busca das esmeraldas pelo sertão, a formação do Brasil contada em verso.", poemas_de_paginas([("O Caçador de Esmeraldas","O Caçador de Esmeraldas")])))

d=api({"action":"parse","page":"Poesias Infantis","prop":"links","format":"json"})
infantis=[(l["*"], re.sub(r" \(Olavo Bilac\)$","",l["*"])) for l in d["parse"]["links"] if not l["*"].startswith(("Autor:","Categoria:","Poesias Infantis/")) and l["*"]!="Fábulas"]
secoes.append(("Poesias Infantis","Os poemas de 1904 para as crianças aprenderem a ler: a pátria, a casa, os meses, as estações e o trabalho, em verso simples e musical.", poemas_de_paginas(infantis)))

tarde=[("Tarde (1919)A um poeta" if a=="A um poeta (Olavo Bilac)" else a, r) for a,r in links("Tarde")]
secoes.append(("Tarde","O livro póstumo de 1919, noventa e oito sonetos do poeta maduro: a língua portuguesa, a pátria, a natureza no entardecer e a serenidade diante da morte.", poemas_de_paginas(tarde)))

out=[]; total=0
for nome,intro,poemas in secoes:
    out.append(f"## {nome}\n\n{intro}")
    for titulo,corpo in poemas:
        out.append(f"## {titulo}\n\n{corpo}"); total+=1
    print(nome, len(poemas), "poemas", sum(len(c.split()) for _,c in poemas), "palavras")
texto="\n\n".join(out)+"\n"
open(os.path.join(BASE,"via-lactea-e-outros-poemas.txt"),"w",encoding="utf-8").write(texto)
print("TOTAL poemas",total,"palavras",len(texto.split()),"faltando",faltando)
json.dump({"secoes":[(n,len(p)) for n,_,p in secoes],"total":total,"palavras":len(texto.split()),"faltando":faltando},open(os.path.join(BASE,"resumo.json"),"w"),ensure_ascii=False)
