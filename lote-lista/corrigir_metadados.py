#!/usr/bin/env python3
"""Corrige metadados de EPUB/PDF já gerados: título limpo, descrição,
data, meta cover (Kindle), PDF com /Info no trailer."""
import os, re, json, zipfile, glob, html, shutil
BASE=os.path.dirname(os.path.abspath(__file__))
ED=os.path.join(BASE,"..","site","edicoes")
cat=json.load(open(os.path.join(BASE,"..","site","catalogo.json"),encoding="utf-8"))
por_slug={l["slug"]:l for l in cat}
n_epub=n_pdf=0
for epub in sorted(glob.glob(os.path.join(ED,"*-modernizado.epub"))):
    slug=os.path.basename(epub).replace("-modernizado.epub","")
    livro=por_slug.get(slug)
    if not livro: continue
    zin=zipfile.ZipFile(epub)
    opf=zin.read("OEBPS/content.opf").decode("utf-8")
    if 'name="cover"' in opf and "— edição modernizada</dc:title>" not in opf:
        zin.close(); continue
    titulo,autor=livro["titulo"],livro["autor"]
    opf=re.sub(r"<dc:title>.*?</dc:title>",f"<dc:title>{html.escape(titulo)}</dc:title>",opf)
    if "<dc:description>" not in opf:
        desc=f"{titulo}, de {autor}, com a ortografia atualizada e o vocabulário arcaico atualizado, sem reescrever a obra."
        opf=opf.replace("</metadata>",f"<dc:description>{html.escape(desc)}</dc:description>\n<dc:date>2026-12-21</dc:date>\n<meta name=\"cover\" content=\"capa-img\"/>\n</metadata>")
    tmp=epub+".tmp"
    with zipfile.ZipFile(tmp,"w") as zout:
        for item in zin.infolist():
            dados=zin.read(item.filename)
            if item.filename=="OEBPS/content.opf": dados=opf.encode("utf-8")
            compress=zipfile.ZIP_STORED if item.filename=="mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(zipfile.ZipInfo(item.filename),dados,compress_type=compress)
    zin.close(); shutil.move(tmp,epub); n_epub+=1
for pdf in sorted(glob.glob(os.path.join(ED,"*-modernizado.pdf"))):
    dados=open(pdf,"rb").read()
    if b"/Info" in dados[-400:]: continue
    m=re.findall(rb"(\d+) 0 obj\s*<< /Title",dados)
    root=re.findall(rb"/Root (\d+) 0 R",dados)
    if not m or not root: continue
    info_id,root_id=m[-1].decode(),root[-1].decode()
    # objetos contados pelo maior id presente
    ids=[int(x) for x in re.findall(rb"(?m)^(\d+) 0 obj",dados)]
    size=max(ids)+1
    xref_pos=len(dados)
    acrescimo=(b"xref\n0 1\n0000000000 65535 f \n"
               b"trailer\n<< /Size "+str(size).encode()+b" /Root "+root_id.encode()+
               b" 0 R /Info "+info_id.encode()+b" 0 R >>\nstartxref\n"+
               str(xref_pos).encode()+b"\n%%EOF\n")
    open(pdf,"ab").write(acrescimo); n_pdf+=1
print("epubs corrigidos",n_epub,"pdfs corrigidos",n_pdf)
