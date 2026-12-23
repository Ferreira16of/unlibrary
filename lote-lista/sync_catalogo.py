#!/usr/bin/env python3
"""Monta o catálogo da coleção a partir dos manifests + infos, constrói
o que falta (capa/EPUB/PDF), grava site/catalogo.json (reserva) e
sobe pro banco (escrita com chave de serviço, fora do site)."""
import os, sys, json, glob, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lote_build

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(BASE, "..", "site")
EDICOES = os.path.join(SITE, "edicoes")

EXISTENTES = [
    ("dom-casmurro", "Dom Casmurro", "Machado de Assis", 1899),
    ("memorias-postumas-de-bras-cubas", "Memórias póstumas de Brás Cubas", "Machado de Assis", 1881),
    ("quincas-borba", "Quincas Borba", "Machado de Assis", 1891),
    ("os-maias", "Os Maias", "Eça de Queiroz", 1888),
    ("os-lusiadas", "Os Lusíadas", "Luís de Camões", 1572),
    ("iracema", "Iracema", "José de Alencar", 1865),
    ("papeis-avulsos", "Papéis avulsos", "Machado de Assis", 1882),
    ("a-cidade-e-as-serras", "A cidade e as serras", "Eça de Queiroz", 1901),
    ("o-primo-basilio", "O primo Basílio", "Eça de Queiroz", 1878),
    ("historias-sem-data", "Histórias sem data", "Machado de Assis", 1884),
    ("contos-eca", "Contos", "Eça de Queiroz", 1902),
    ("o-cortico", "O Cortiço", "Aluísio Azevedo", 1890),
    ("triste-fim-de-policarpo-quaresma", "Triste Fim de Policarpo Quaresma", "Lima Barreto", 1915),
    ("o-ateneu", "O Ateneu", "Raul Pompeia", 1888),
    ("o-guarani", "O Guarani", "José de Alencar", 1857),
    ("helena", "Helena", "Machado de Assis", 1876),
    ("amor-de-perdicao", "Amor de Perdição", "Camilo Castelo Branco", 1862),
    ("o-crime-do-padre-amaro", "O Crime do Padre Amaro", "Eça de Queiroz", 1875),
    ("cinco-minutos", "Cinco Minutos", "José de Alencar", 1856),
    ("a-reliquia", "A Relíquia", "Eça de Queiroz", 1887),
    ("iaia-garcia", "Iaiá Garcia", "Machado de Assis", 1878),
    ("a-escrava-isaura", "A Escrava Isaura", "Bernardo Guimarães", 1875),
]

def carregar_infos():
    infos = {}
    for caminho in sorted(glob.glob(os.path.join(BASE, "info-*.json"))):
        try:
            dados = json.load(open(caminho, encoding="utf-8"))
            if isinstance(dados, dict):
                infos.update(dados)
        except Exception as e:
            print("info ilegível", caminho, e)
    return infos

PALAVRAS_POR_MINUTO = 180  # velocidade de leitura declarada do tempo estimado

def palavras_epub(slug):
    """Conta as palavras do texto integral do EPUB da casa."""
    import zipfile, html as _html
    caminho = os.path.join(EDICOES, slug + "-modernizado.epub")
    if not os.path.exists(caminho):
        return None
    total = 0
    with zipfile.ZipFile(caminho) as z:
        for nome in sorted(z.namelist()):
            if re.search(r"cap\d+\.xhtml$", nome):
                x = z.read(nome).decode("utf-8", "ignore")
                total += len(_html.unescape(re.sub(r"<[^>]+>", " ", x)).split())
    return total or None

def tempo_de_leitura(slug, palavras=None):
    palavras = palavras or palavras_epub(slug)
    if not palavras:
        raise ValueError(f"sem texto pra calcular tempo de leitura: {slug}")
    return max(1, round(palavras / PALAVRAS_POR_MINUTO))

def montar(construir_faltantes=True):
    infos = carregar_infos()
    catalogo, pendentes = [], []
    vistos = set()
    ordem = 0
    for slug, titulo, autor, ano in EXISTENTES:
        info = infos.get(slug, {})
        ordem += 1
        catalogo.append(entrada(slug, titulo, autor, ano, info, ordem, destaque=True))
        vistos.add(slug)
    for manifest_path in sorted(glob.glob(os.path.join(BASE, "*", "manifest.json"))):
        pasta = os.path.dirname(manifest_path)
        try:
            manifest = json.load(open(manifest_path, encoding="utf-8"))
        except Exception:
            continue
        for item in manifest:
            slug = item.get("slug")
            if not slug or slug in vistos:
                continue
            if item.get("status") != "pronto":
                pendentes.append(item)
                continue
            txt = os.path.join(pasta, slug + ".txt")
            if not os.path.exists(txt):
                pendentes.append({**item, "motivo_pendencia": "arquivo de texto ausente"})
                continue
            info = {**item, **infos.get(slug, {})}
            ano = info.get("ano") or item.get("ano")
            epub = os.path.join(EDICOES, slug + "-modernizado.epub")
            if construir_faltantes and not os.path.exists(epub):
                texto = open(txt, encoding="utf-8").read()
                r = lote_build.construir(slug, item["titulo"], item["autor"], ano, texto, info)
                print("construído", r, flush=True)
                item["palavras"] = r["palavras"]
            ordem += 1
            catalogo.append(entrada(slug, item["titulo"], item["autor"], ano, info,
                                    ordem, destaque=False,
                                    palavras=item.get("palavras")))
            vistos.add(slug)
    return catalogo, pendentes

def ano_int(ano):
    if isinstance(ano, int):
        return ano
    if not ano:
        return None
    m = __import__("re").search(r"(\d{3,4})", str(ano))
    if not m:
        return None
    v = int(m.group(1))
    return -v if "a.C" in str(ano) else v

import re as _re, unicodedata as _ud
def _sem_acento(t):
    return "".join(c for c in _ud.normalize("NFD", str(t or "")) if _ud.category(c) != "Mn").lower()
STOP=set("para com uma uns umas dos das pelo pela pelos pelas que nao mais como quando onde sobre entre depois antes muito pouco tambem ainda assim entao porque pois sua seu suas seus dele dela deles delas este esta estes estas esse essa isso aquilo aquele aquela era sao foi ser ter tem tinha havia".split())
SUBGENEROS=[("horror","Terror e horror"),("terror","Terror e horror"),("fabula","Fábula moral"),
 ("conto","Conto clássico"),("romance","Romance clássico"),("poesia epica","Poesia épica"),
 ("poema epico","Poesia épica"),("poesia","Poesia lírica"),("teatro","Teatro clássico"),
 ("filosofia","Filosofia clássica"),("novela","Novela clássica"),("fantasia","Fantasia clássica"),
 ("doutrina","Espiritismo"),("carta","Relato histórico"),("panfleto","Ensaio político")]
def _rotulo(t):
    # capitalização consistente: primeira letra maiúscula, resto como veio
    t=str(t or "").strip()
    return t[:1].upper()+t[1:] if t else t
def subgenero_de(info):
    if info.get("subgenero"): return _rotulo(info["subgenero"])
    g=_sem_acento(info.get("genero"))
    for chave,sub in SUBGENEROS:
        if chave in g: return sub
    return _rotulo(info.get("genero")) or "Clássico"
def palavras_chave_de(titulo,autor,ano,info):
    termos=[]
    def add(t):
        t=str(t or "").strip()
        if t and _sem_acento(t) not in [_sem_acento(x) for x in termos]: termos.append(t)
    add(titulo); add(autor)
    for parte in _re.split(r"\s+", titulo+" "+autor): add(parte.strip(",."))
    add(info.get("genero")); add(subgenero_de(info))
    if ano: add(str(abs(ano))); add("século "+str(abs(ano)//100+1) if ano>0 else "antiguidade")
    for tema in info.get("temas") or []:
        add(tema.get("titulo") if isinstance(tema,dict) else tema)
    for p in info.get("personagens") or []:
        add(p.get("nome") if isinstance(p,dict) else p)
    add(info.get("nivel")); add(info.get("idade")); add(info.get("indicado"))
    texto=" ".join(str(info.get(k) or "") for k in ("sinopse","autor_bio","citacao","motivo"))
    for tema in info.get("temas") or []:
        texto+=" "+(str(tema.get("texto","")) if isinstance(tema,dict) else "")
    for f in info.get("faq") or []:
        if isinstance(f,dict): texto+=" "+str(f.get("pergunta",""))+" "+str(f.get("resposta",""))
    freq={}
    for w in _re.findall(r"[A-Za-zÀ-ÿ]{4,}", texto):
        wl=_sem_acento(w)
        if wl in STOP: continue
        freq[wl]=freq.get(wl,0)+1
    for w,_ in sorted(freq.items(), key=lambda kv:-kv[1]):
        if len(termos)>=70: break
        add(w)
    base=["clássico","literatura","livro","leitura","ortografia atualizada","edição modernizada",
          "epub","pdf","kindle","baixar livro","ler online","biblioteca","obra clássica",
          "domínio público","autor clássico"]
    for b in base:
        if len(termos)>=55: break
        add(b)
    return termos[:80]

def entrada(slug, titulo, autor, ano, info, ordem, destaque, palavras=None):
    ano = ano_int(ano)
    tempo = tempo_de_leitura(slug, palavras)
    return {
        "slug": slug, "titulo": titulo, "autor": autor, "ano": ano,
        "genero": _rotulo(info.get("genero")) or "Clássico", "subgenero": subgenero_de(info),
        "palavras_chave": palavras_chave_de(titulo, autor, ano, info),
        "nivel": info.get("nivel") or "Médio",
        "idade": info.get("idade") or "livre", "indicado": info.get("indicado") or "quem gosta de clássicos",
        "sinopse": info.get("sinopse"), "temas": info.get("temas") or [],
        "personagens": info.get("personagens") or [{"nome": "O eu lírico", "descricao": "A voz que fala nos poemas e conduz o olhar do leitor pela obra de " + autor + "."}], "faq": info.get("faq") or [],
        "autor_bio": info.get("autor_bio") or "", "citacao": info.get("citacao") or titulo,
        "motivo": info.get("motivo") or subgenero_de(info), "tempo_leitura_min": tempo,
        "capa_url": f"/edicoes/{slug}-capa.jpg",
        "epub_url": f"/edicoes/{slug}-modernizado.epub",
        "pdf_url": f"/edicoes/{slug}-modernizado.pdf",
        "destaque": destaque, "ordem": ordem,
    }

def subir_banco(catalogo):
    env = {}
    env_path = os.path.join(BASE, "..", ".env")
    if not os.path.exists(env_path):
        print("sem .env, banco não atualizado")
        return
    for linha in open(env_path, encoding="utf-8"):
        if "=" in linha:
            k, v = linha.strip().split("=", 1)
            env[k] = v
    url = env["SUPABASE_URL"] + "/rest/v1/livros"
    chave = env["SUPABASE_SERVICE_ROLE_KEY"]
    import time, urllib.error
    for i in range(0, len(catalogo), 15):
        lote = catalogo[i:i+15]
        for tentativa in range(3):
            req = urllib.request.Request(url, data=json.dumps(lote).encode(), method="POST", headers={
                "apikey": chave, "Authorization": "Bearer " + chave,
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates,return=minimal",
            })
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    print("banco lote", i, r.status)
                break
            except urllib.error.HTTPError as e:
                print("banco lote", i, e.code, e.read().decode()[:300],
                      [x["slug"] for x in lote])
                break
            except Exception as e:
                print("banco lote", i, "tentativa", tentativa, e)
                time.sleep(2)

if __name__ == "__main__":
    catalogo, pendentes = montar()
    destino = os.path.join(SITE, "catalogo.json")
    json.dump(catalogo, open(destino, "w", encoding="utf-8"), ensure_ascii=False)
    print("catálogo:", len(catalogo), "livros · pendentes:", len(pendentes))
    json.dump(pendentes, open(os.path.join(BASE, "pendentes.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    subir_banco(catalogo)
