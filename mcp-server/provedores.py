"""
Provedores de livros da UnLibrary — a camada modular da biblioteca.

A ideia central (e o que você pediu pra estudar): a interface do site e o
servidor MCP NÃO sabem de onde o livro vem. Eles conversam com uma
interface única, a classe `Provedor`, e cada fonte legal implementa essa
interface do seu jeito.

Pra plugar um provedor novo:
    1. Crie uma classe que herda de `Provedor`.
    2. Implemente `buscar(termo, limite)` e `detalhes(id_livro)`.
    3. Devolva sempre dicionários no formato de `livro_padrao()`.
    4. Registre a instância em `PROVEDORES`, no fim deste arquivo.
Pronto: site e MCP enxergam o provedor novo sem mudar uma linha.

Regra da casa: só entra provedor com conteúdo legal — domínio público,
acervo aberto ou arquivo do próprio usuário. Nada de fonte pirata.
"""

import json
import os
import urllib.parse
import urllib.request

# Toda requisição leva um User-Agent identificável: é etiqueta básica
# com APIs públicas e a Open Library pede isso explicitamente.
CABECALHOS = {"User-Agent": "UnLibrary/1.0 (projeto de estudo MCP)"}


def _get_json(url: str, timeout: int = 45) -> dict:
    # 45s porque a busca do Gutendex às vezes demora; fonte lenta é
    # melhor que fonte "fora do ar" por impaciência nossa.
    """GET simples que devolve JSON. Só biblioteca padrão, sem pip install."""
    pedido = urllib.request.Request(url, headers=CABECALHOS)
    with urllib.request.urlopen(pedido, timeout=timeout) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


def livro_padrao(**campos) -> dict:
    """
    O formato único de livro que todo provedor devolve.

    É este dicionário que a interface desenha. Se um provedor novo
    preencher estes campos, ele funciona no site e no MCP na hora.
    Campos que a fonte não tem ficam como None — a interface trata.
    """
    base = {
        "id": None,            # id dentro do provedor (ex.: "OL1003040W", "55752")
        "provedor": None,      # nome curto do provedor (ex.: "openlibrary")
        "titulo": None,
        "autores": [],         # lista de nomes
        "ano": None,           # ano da primeira edição, quando a fonte sabe
        "idiomas": [],         # códigos tipo "pt", "en"
        "capa": None,          # URL da capa, ou None (site desenha capa tipográfica)
        "resumo": None,        # sinopse curta, quando existe
        "assuntos": [],        # temas/etiquetas
        "link_leitura": None,  # onde ler legalmente (página ou arquivo aberto)
        "link_fonte": None,    # página do livro na fonte original
        "dominio_publico": None,  # True/False quando a fonte declara
    }
    base.update(campos)
    return base


class Provedor:
    """Interface única. Todo provedor implementa buscar() e detalhes()."""

    nome = "base"          # identificador curto, sem espaço
    rotulo = "Base"        # nome bonito pra mostrar na interface
    descricao = ""         # uma frase: o que é esta fonte

    def buscar(self, termo: str, limite: int = 12) -> list[dict]:
        raise NotImplementedError

    def detalhes(self, id_livro: str) -> dict:
        raise NotImplementedError

    def ficha(self) -> dict:
        """Cartão de apresentação do provedor (usado em listar_provedores)."""
        return {"nome": self.nome, "rotulo": self.rotulo, "descricao": self.descricao}


class OpenLibrary(Provedor):
    """
    Open Library (openlibrary.org) — catálogo aberto mantido pelo
    Internet Archive. API pública, sem chave. Ótima pra metadados e
    capas; a leitura, quando existe, acontece lá (empréstimo digital).
    """

    nome = "openlibrary"
    rotulo = "Open Library"
    descricao = "Catálogo aberto do Internet Archive: metadados e capas de milhões de edições."

    def buscar(self, termo: str, limite: int = 12) -> list[dict]:
        params = urllib.parse.urlencode({
            "q": termo,
            "limit": limite,
            "fields": "key,title,author_name,first_publish_year,cover_i,language,subject",
        })
        dados = _get_json(f"https://openlibrary.org/search.json?{params}")
        livros = []
        for doc in dados.get("docs", []):
            capa = None
            if doc.get("cover_i"):
                capa = f"https://covers.openlibrary.org/b/id/{doc['cover_i']}-M.jpg"
            livros.append(livro_padrao(
                id=doc["key"].replace("/works/", ""),
                provedor=self.nome,
                titulo=doc.get("title"),
                autores=doc.get("author_name", []),
                ano=doc.get("first_publish_year"),
                idiomas=doc.get("language", [])[:4],
                capa=capa,
                assuntos=doc.get("subject", [])[:5],
                link_fonte=f"https://openlibrary.org{doc['key']}",
            ))
        return livros

    def detalhes(self, id_livro: str) -> dict:
        dados = _get_json(f"https://openlibrary.org/works/{id_livro}.json")
        resumo = dados.get("description")
        if isinstance(resumo, dict):  # a API às vezes manda {"value": "..."}
            resumo = resumo.get("value")
        capa = None
        if dados.get("covers"):
            capa = f"https://covers.openlibrary.org/b/id/{dados['covers'][0]}-L.jpg"
        return livro_padrao(
            id=id_livro,
            provedor=self.nome,
            titulo=dados.get("title"),
            capa=capa,
            resumo=resumo,
            assuntos=dados.get("subjects", [])[:8],
            link_fonte=f"https://openlibrary.org/works/{id_livro}",
        )


class Gutendex(Provedor):
    """
    Project Gutenberg via Gutendex (gutendex.com) — API pública, sem
    chave, sobre o acervo do Gutenberg: só domínio público, com link
    de leitura/download legal do arquivo aberto (HTML, EPUB, texto).
    """

    nome = "gutenberg"
    rotulo = "Project Gutenberg"
    descricao = "Clássicos em domínio público, com leitura e download legais do arquivo aberto."

    def _converter(self, item: dict) -> dict:
        formatos = item.get("formats", {})
        # Preferimos ler no navegador (HTML); EPUB/texto são o plano B.
        leitura = (
            formatos.get("text/html")
            or formatos.get("application/epub+zip")
            or formatos.get("text/plain; charset=utf-8")
        )
        return livro_padrao(
            id=str(item["id"]),
            provedor=self.nome,
            titulo=item.get("title"),
            autores=[a["name"] for a in item.get("authors", [])],
            idiomas=item.get("languages", []),
            capa=formatos.get("image/jpeg"),
            resumo=(item.get("summaries") or [None])[0],
            assuntos=item.get("subjects", [])[:5],
            link_leitura=leitura,
            link_fonte=f"https://www.gutenberg.org/ebooks/{item['id']}",
            dominio_publico=not item.get("copyright", True),
        )

    def buscar(self, termo: str, limite: int = 12) -> list[dict]:
        params = urllib.parse.urlencode({"search": termo})
        dados = _get_json(f"https://gutendex.com/books/?{params}")
        return [self._converter(item) for item in dados.get("results", [])[:limite]]

    def detalhes(self, id_livro: str) -> dict:
        dados = _get_json(f"https://gutendex.com/books/{id_livro}")
        return self._converter(dados)


class ArquivosProprios(Provedor):
    """
    Terceiro provedor, o esqueleto documentado: os livros do próprio
    usuário, numa pasta local com um `catalogo.json`.

    Ele existe pra mostrar o ponto da arquitetura: plugar uma fonte
    nova é só implementar buscar/detalhes devolvendo `livro_padrao()`.
    Pra usar de verdade, edite `livros-proprios/catalogo.json` com os
    seus arquivos (ex.: os e-books que você mesmo publicou) e aponte
    `link_leitura` pros arquivos ou pras páginas de venda/leitura.
    """

    nome = "meus-livros"
    rotulo = "Meus livros"
    descricao = "Arquivos do próprio usuário, catalogados numa pasta local (catalogo.json)."

    def __init__(self, pasta: str | None = None):
        if pasta is None:
            pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "livros-proprios")
        self.arquivo = os.path.join(pasta, "catalogo.json")

    def _catalogo(self) -> list[dict]:
        if not os.path.exists(self.arquivo):
            return []
        with open(self.arquivo, encoding="utf-8") as f:
            return json.load(f)

    def buscar(self, termo: str, limite: int = 12) -> list[dict]:
        termo = termo.lower()
        achados = []
        for item in self._catalogo():
            texto = (item.get("titulo", "") + " " + " ".join(item.get("autores", []))).lower()
            if termo in texto:
                achados.append(livro_padrao(provedor=self.nome, **item))
        return achados[:limite]

    def detalhes(self, id_livro: str) -> dict:
        for item in self._catalogo():
            if str(item.get("id")) == str(id_livro):
                return livro_padrao(provedor=self.nome, **item)
        raise LookupError(f"Livro {id_livro} não está no catálogo local.")


# Registro central: é SÓ aqui que um provedor novo entra.
PROVEDORES: dict[str, Provedor] = {
    p.nome: p for p in [OpenLibrary(), Gutendex(), ArquivosProprios()]
}


def buscar_em_todos(termo: str, limite_por_provedor: int = 8) -> dict:
    """
    Busca em todos os provedores e junta o resultado, sem derrubar a
    busca inteira se uma fonte estiver fora do ar: o erro dela volta
    no campo `erros`, e os outros provedores respondem normalmente.
    """
    livros, erros = [], {}
    for provedor in PROVEDORES.values():
        try:
            livros.extend(provedor.buscar(termo, limite_por_provedor))
        except Exception as erro:  # fonte fora do ar não pode quebrar a biblioteca
            erros[provedor.nome] = str(erro)
    return {"termo": termo, "total": len(livros), "livros": livros, "erros": erros}
