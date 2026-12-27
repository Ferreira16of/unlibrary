#!/usr/bin/env python3
"""Regenera os hashes do CSP em site/vercel.json.

Por que: o CSP da UnLibrary nao usa 'unsafe-inline' em script-src nem em
style-src (elemento). Cada <script>/<style> inline das paginas entra pelo
hash sha256 do conteudo exato. Se voce editar qualquer script/estilo inline
(index.html, paginas editoriais, livro/, autor/, genero/ etc.) e publicar
sem rodar isto, o navegador bloqueia aquele bloco e a pagina quebra.

Uso, na raiz do repo:  python3 ferramentas/csp-hashes.py
Ele varre site/**/*.html, recalcula os hashes e reescreve so o valor do
Content-Security-Policy em site/vercel.json.

UNIAO, nunca substituicao: hash que ja estava no CSP fica. HTML antigo
em cache/SW de quem ja abriu ainda pode chegar com o bloco inline da
versao anterior; tirar o hash velho no mesmo deploy quebra essa pagina.
Limpeza de hash morto e frente separada, com o portao verde depois.
Depois de rodar isto, SEMPRE: python3 ferramentas/verificar-deploy.py

O unico 'unsafe-inline' que fica e style-src-attr: o app monta larguras e
cores dinamicas em atributos style="" (progresso de leitura, graficos do
painel), valores que nao da pra hashear. Handler inline nao existe mais
(script-src-attr 'none'); capa externa que falha usa data-capa-reserva.
"""
import base64, hashlib, json, pathlib, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITE = RAIZ / "site"

def hashes():
    scripts, estilos = set(), set()
    for pagina in SITE.rglob("*.html"):
        texto = pagina.read_text(encoding="utf-8", errors="ignore")
        for attrs, corpo in re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", texto, re.S):
            if "application/ld+json" in attrs:
                continue
            scripts.add(base64.b64encode(hashlib.sha256(corpo.encode()).digest()).decode())
        for corpo in re.findall(r"<style[^>]*>(.*?)</style>", texto, re.S):
            estilos.add(base64.b64encode(hashlib.sha256(corpo.encode()).digest()).decode())
    return sorted(scripts), sorted(estilos)

def montar_csp(scripts, estilos):
    sh = " ".join(f"'sha256-{h}'" for h in scripts)
    eh = " ".join(f"'sha256-{h}'" for h in estilos)
    return (
        "default-src 'self'; "
        f"script-src 'self' {sh}; "
        "script-src-attr 'none'; "
        f"style-src 'self' https://fonts.googleapis.com {eh}; "
        "style-src-attr 'unsafe-inline'; "
        "font-src 'self' data: https://fonts.gstatic.com; "
        "img-src 'self' data: blob: https://covers.openlibrary.org https://archive.org "
        "https://*.us.archive.org https://m.media-amazon.com "
        "https://images-na.ssl-images-amazon.com https://images-eu.ssl-images-amazon.com; "
        "connect-src 'self' https://ysfpkfqoxuzykftohzpg.supabase.co "
        "wss://ysfpkfqoxuzykftohzpg.supabase.co https://covers.openlibrary.org "
        "https://archive.org https://*.us.archive.org "
        "https://fonts.googleapis.com https://fonts.gstatic.com; "
        "media-src 'self' data: blob:; worker-src 'self' blob:; manifest-src 'self'; "
        "frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'; "
        "upgrade-insecure-requests"
    )

def main():
    scripts, estilos = hashes()
    caminho = SITE / "vercel.json"
    config = json.loads(caminho.read_text(encoding="utf-8"))
    # uniao com os hashes que ja estavam no CSP (ver docstring)
    atual = ""
    for regra in config["headers"]:
        if regra["source"] == "/(.*)":
            for cabecalho in regra["headers"]:
                if cabecalho["key"] == "Content-Security-Policy":
                    atual = cabecalho["value"]
    for parte in atual.split(";"):
        parte = parte.strip()
        if parte.startswith("script-src "):
            scripts = sorted(set(scripts) | set(
                re.findall(r"'sha256-([^']+)'", parte)))
        if parte.startswith("style-src "):
            estilos = sorted(set(estilos) | set(
                re.findall(r"'sha256-([^']+)'", parte)))
    csp = montar_csp(scripts, estilos)
    for regra in config["headers"]:
        if regra["source"] == "/(.*)":
            for cabecalho in regra["headers"]:
                if cabecalho["key"] == "Content-Security-Policy":
                    cabecalho["value"] = csp
    caminho.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CSP regenerado: {len(scripts)} hashes de script, {len(estilos)} de estilo.")

if __name__ == "__main__":
    sys.exit(main())
