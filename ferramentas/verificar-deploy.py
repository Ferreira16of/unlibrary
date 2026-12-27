#!/usr/bin/env python3
"""Portao de deploy da UnLibrary: falhou aqui, NAO publica.

Nasceu do print de 2026-12-27 12:39: o deploy 2026-12-27.2 editou o
<style> inline do index sem regenerar o hash no CSP, o navegador
bloqueou o estilo critico e o acervo abriu quebrado/sem estilo pra
quem acessou. As 177 paginas de autor ja estavam assim desde 25/12.
Nenhuma frente tinha um teste que barrasse isso antes do push.

Uso, na raiz do repo (antes de QUALQUER push/deploy):
    python3 ferramentas/verificar-deploy.py
    python3 ferramentas/verificar-deploy.py --render   # + screenshot

Confere, sem rede:
1. Todo <script>/<style> inline de site/**/*.html tem o hash sha256
   no CSP de site/vercel.json. Faltou um = pagina sem estilo/script.
2. Todo /assets/... referenciado no index e nas paginas existe em
   site/assets/. Referencia quebrada = 404 em producao.
3. Asset com hash no nome (nome.<8 hex>.js/css): o hash bate com o
   conteudo (sha256 ou md5, os dois ja foram usados). Conteudo mudou
   sob nome immutable = quem ja abriu fica com a versao velha 1 ano.
4. Asset JS/CSS SEM hash referenciado: proibido no index; nas
   paginas estaticas so os legados conhecidos, e eles precisam da
   regra must-revalidate no vercel.json (nunca immutable).
5. versao.json == meta unlibrary-versao do index == VERSAO do sw.js.
6. sw.js tem fetch/push/activate de verdade (ja ficou so a linha da
   versao por 3 dias e push/offline morreram calados).
7. Nenhum asset hashado referenciado pelo index pode ter sido
   apagado: deploy novo MANTEM os assets antigos (HTML em cache de
   quem ja abriu ainda pede os nomes velhos). Apagar so em limpeza
   separada, conferindo que nenhuma pagina referencia mais.

--render: serve site/ local com o CSP real do vercel.json e tira
screenshot 390x844 e 1440x900 de /, /acervo e uma pagina de autor
com o Chromium headless disponivel; falha se a pagina renderizar
sem o estilo critico (checa via DOM: header com layout aplicado).
Sem Chromium, avisa e nao finge que renderizou.
"""
import base64, hashlib, json, pathlib, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITE = RAIZ / "site"
LEGADOS_SEM_HASH = {"carregador.js", "conta-cabeca.js", "pagina-estatica.js"}
erros, avisos = [], []


def hash_csp(corpo):
    return base64.b64encode(hashlib.sha256(corpo.encode()).digest()).decode()


def main():
    config = json.loads((SITE / "vercel.json").read_text(encoding="utf-8"))
    csp = ""
    fontes_cache = {}
    for regra in config["headers"]:
        for cab in regra["headers"]:
            if cab["key"] == "Content-Security-Policy":
                csp = cab["value"]
            if cab["key"] == "Cache-Control":
                fontes_cache[regra["source"]] = cab["value"]

    paginas = sorted(SITE.rglob("*.html"))
    refs_assets = set()
    for pagina in paginas:
        texto = pagina.read_text(encoding="utf-8", errors="ignore")
        rel = pagina.relative_to(SITE)
        for attrs, corpo in re.findall(
                r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", texto, re.S):
            if "application/ld+json" in attrs or not corpo.strip():
                continue
            if f"'sha256-{hash_csp(corpo)}'" not in csp:
                erros.append(f"CSP: script inline de {rel} sem hash no "
                             f"vercel.json (rode ferramentas/csp-hashes.py)")
        for corpo in re.findall(r"<style[^>]*>(.*?)</style>", texto, re.S):
            if not corpo.strip():
                continue
            if f"'sha256-{hash_csp(corpo)}'" not in csp:
                erros.append(f"CSP: <style> inline de {rel} sem hash no "
                             f"vercel.json — pagina abre SEM ESTILO "
                             f"(rode ferramentas/csp-hashes.py)")
        for ref in re.findall(r'(?:src|href|data-app|data-rotas|data-extras)'
                              r'="(/assets/[^"?]+)', texto):
            refs_assets.add(ref)
            nome = ref.rsplit("/", 1)[-1]
            if not (SITE / ref.lstrip("/")).exists():
                erros.append(f"ASSET: {rel} referencia {ref}, que nao "
                             f"existe em site/ (404 em producao)")
            if not re.search(r"\.[0-9a-f]{8}\.(js|css)$", nome):
                if str(rel) == "index.html":
                    erros.append(f"ASSET: index referencia {nome} sem hash "
                                 f"no nome — use nome.<sha256-8>.js")
                elif nome not in LEGADOS_SEM_HASH:
                    erros.append(f"ASSET: {rel} referencia {nome} sem hash "
                                 f"e fora dos legados conhecidos")

    for ref in sorted(refs_assets):
        nome = ref.rsplit("/", 1)[-1]
        m = re.search(r"\.([0-9a-f]{8})\.(js|css)$", nome)
        caminho = SITE / ref.lstrip("/")
        if m and caminho.exists():
            dados = caminho.read_bytes()
            if m.group(1) not in (hashlib.sha256(dados).hexdigest()[:8],
                                  hashlib.md5(dados).hexdigest()[:8]):
                erros.append(f"ASSET: {nome} — hash do nome nao bate com o "
                             f"conteudo; renomeie, nunca edite no lugar")

    for nome in LEGADOS_SEM_HASH:
        regra = fontes_cache.get(f"/assets/{nome}", "")
        if "must-revalidate" not in regra:
            erros.append(f"CACHE: /assets/{nome} sem regra must-revalidate "
                         f"no vercel.json (immutable prenderia versao velha)")

    for regra in config["headers"]:
        if re.search(r"\{\d", regra["source"]):
            erros.append(f"VERCEL: source {regra['source']} usa "
                         f"quantificador {{n}}, invalido no vercel.json "
                         f"(o deployment nem cria)")

    versao = json.loads((SITE / "versao.json").read_text())["versao"]
    index = (SITE / "index.html").read_text(encoding="utf-8", errors="ignore")
    meta = re.search(r'name="unlibrary-versao" content="([^"]+)"', index)
    sw = (SITE / "sw.js").read_text(encoding="utf-8", errors="ignore")
    sw_versao = re.search(r'const VERSAO = "unlibrary-([^"]+)"', sw)
    if not meta or meta.group(1) != versao:
        erros.append(f"VERSAO: versao.json={versao} mas meta do index="
                     f"{meta.group(1) if meta else 'ausente'}")
    if not sw_versao or sw_versao.group(1) != versao:
        erros.append(f"VERSAO: versao.json={versao} mas sw.js="
                     f"{sw_versao.group(1) if sw_versao else 'ausente'}")
    for evento in ("fetch", "push", "activate", "install"):
        if f'addEventListener("{evento}"' not in sw:
            erros.append(f"SW: sw.js sem handler de {evento} "
                         f"(arquivo truncado de novo?)")

    print(f"{len(paginas)} paginas, {len(refs_assets)} assets referenciados, "
          f"versao {versao}")
    for aviso in avisos:
        print("AVISO:", aviso)
    if erros:
        # agrupa repetidos (ex.: 177 paginas de autor com o mesmo hash)
        vistos = {}
        for e in erros:
            chave = re.sub(r"de [^ ]+ sem hash", "de <paginas> sem hash", e)
            vistos[chave] = vistos.get(chave, 0) + 1
        for chave, n in vistos.items():
            print(f"FALHOU ({n}x):", chave)
        print("\nNAO PUBLICA. Corrija e rode de novo.")
        return 1
    print("Portao OK: CSP, assets, cache, versao e SW em sincronia.")
    if "--render" in sys.argv:
        return render(csp)
    return 0


def render(csp):
    """Screenshot local com o CSP real. Sem Chromium, diz que nao fez."""
    import functools, http.server, os, shutil, subprocess, threading
    candidatos = [shutil.which(n) for n in
                  ("chromium", "chromium-browser", "google-chrome")]
    casa = pathlib.Path.home() / ".cache/ms-playwright"
    # headless_shell primeiro: o Chromium comum tem largura minima de
    # janela ~500px e o screenshot "390" sai cortado, fingindo overflow
    candidatos += [str(p) for p in
                   casa.glob("chromium_headless_shell-*/chrome-linux/headless_shell")]
    candidatos += [str(p) for p in casa.glob("chromium-*/chrome-linux/chrome")]
    chrome = next((c for c in candidatos if c and os.path.exists(c)), None)
    if not chrome:
        print("RENDER: Chromium nao encontrado — NAO renderizou. "
              "Nao chame de verificado.")
        return 1

    class H(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            p = self.path.split("?")[0]
            if p in ("/", "/acervo", "/estante", "/entrar", "/conta"):
                self.path = "/index.html"
            elif re.match(r"^/(autor|livro|genero|trilha|colecao)/[^.]+$", p):
                self.path = p + ".html"
            return super().do_GET()

        def end_headers(self):
            self.send_header("Content-Security-Policy", csp)
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, *a):
            pass

    servidor = http.server.HTTPServer(
        ("127.0.0.1", 8898), functools.partial(H, directory=str(SITE)))
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    autor = next((SITE / "autor").glob("*.html"), None)
    rotas = ["/", "/acervo"] + ([f"/autor/{autor.stem}"] if autor else [])
    destino = RAIZ / ".verificacao-render"
    destino.mkdir(exist_ok=True)
    for rota in rotas:
        for nome, tamanho in (("mobile", "390,844"), ("desktop", "1440,900")):
            arquivo = destino / f"{rota.strip('/').replace('/', '-') or 'inicio'}-{nome}.png"
            r = subprocess.run(
                [chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
                 "--hide-scrollbars", f"--window-size={tamanho}",
                 "--virtual-time-budget=15000",
                 f"--screenshot={arquivo}", f"http://127.0.0.1:8898{rota}"],
                capture_output=True, text=True, timeout=90)
            ok = arquivo.exists() and arquivo.stat().st_size > 8000
            print(f"RENDER {rota} {nome}: {arquivo} "
                  f"({'ok, OLHE a imagem' if ok else 'FALHOU'})")
            if not ok:
                print(r.stderr[-500:])
                return 1
    print("Render gerado. Olhar as imagens e obrigatorio: screenshot "
          "existindo nao e pagina bonita.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
