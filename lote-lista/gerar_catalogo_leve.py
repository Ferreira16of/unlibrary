"""Gera catalogo-leve.json + livro-dados/<slug>.json a partir de
site/catalogo.json. Rodar sempre que o catalogo completo mudar:
o site carrega o leve (listas/busca) e busca o detalhe por livro.
Uso: python3 lote-lista/gerar_catalogo_leve.py
"""
import json, os
RAIZ = os.path.join(os.path.dirname(__file__), "..", "site")
LEVE = ["slug","titulo","autor","ano","genero","subgenero","nivel","idade",
        "indicado","citacao","tempo_leitura_min","destaque","ordem",
        "capa_externa_url","capa_externa_fonte"]
DETALHE = ["sinopse","temas","personagens","faq","autor_bio","motivo"]
def _rotulo(t):
    # capitalização consistente: primeira letra maiúscula, resto como veio
    t = str(t or "").strip()
    return t[:1].upper() + t[1:] if t else t
catalogo = json.load(open(os.path.join(RAIZ, "catalogo.json")))
leve = []
os.makedirs(os.path.join(RAIZ, "livro-dados"), exist_ok=True)
for l in catalogo:
    x = {k: l[k] for k in LEVE if k in l}
    for campo in ("genero", "subgenero"):
        if x.get(campo): x[campo] = _rotulo(x[campo])
    if l.get("capa_url") and l["capa_url"] != f"/edicoes/{l['slug']}-capa.jpg":
        x["capa_url"] = l["capa_url"]
    if l.get("epub_url") and l["epub_url"] != f"/edicoes/{l['slug']}-modernizado.epub":
        x["epub_url"] = l["epub_url"]
    if l.get("pdf_url") and l["pdf_url"] != f"/edicoes/{l['slug']}-modernizado.pdf":
        x["pdf_url"] = l["pdf_url"]
    x["palavras_chave"] = (l.get("palavras_chave") or [])[:14]
    x["sinopse"] = (l.get("sinopse") or "")[:200]
    leve.append(x)
    detalhe = {k: l[k] for k in DETALHE if k in l}
    with open(os.path.join(RAIZ, "livro-dados", l["slug"] + ".json"), "w") as f:
        json.dump(detalhe, f, ensure_ascii=False, separators=(",", ":"))
with open(os.path.join(RAIZ, "catalogo-leve.json"), "w") as f:
    json.dump(leve, f, ensure_ascii=False, separators=(",", ":"))
print(len(leve), "livros")
