# UnLibrary — biblioteca digital de domínio público, com MCP

Plataforma de biblioteca pra estudar integrações **MCP** (Model Context
Protocol) com arquitetura modular de provedores. O site busca em fontes
abertas e legais, monta a ficha de cada livro e deixa você guardar uma
estante no navegador. Por trás, um servidor MCP próprio expõe o mesmo
acervo como ferramentas que uma IA pode chamar.

**Fontes ligadas hoje:** [Open Library](https://openlibrary.org)
(catálogo aberto do Internet Archive) e
[Project Gutenberg](https://www.gutenberg.org) via
[Gutendex](https://gutendex.com) (domínio público, com leitura e
download legais do arquivo aberto). Mais um provedor de arquivos
próprios do usuário, catalogados numa pasta local.

## Como as peças conversam

```
                    ┌─────────────────────────────┐
  Você no navegador │  site/index.html            │
  ─────────────────▶│  provedores em JavaScript   │──▶ Open Library API
                    │  (mesma interface)          │──▶ Gutendex API
                    └─────────────────────────────┘

                    ┌─────────────────────────────┐
  IA / cliente MCP  │  mcp-server/servidor_mcp.py │
  ── JSON-RPC ─────▶│  ferramentas:               │──▶ provedores.py
     (stdio)        │  buscar_livros              │     ├─ OpenLibrary
                    │  detalhes_livro             │     ├─ Gutendex
                    │  listar_provedores          │     └─ ArquivosProprios
                    └─────────────────────────────┘
```

O ponto da arquitetura: **a interface não sabe de onde o livro vem.**
Site e servidor MCP conversam com uma interface única de provedor —
`buscar()`, `detalhes()`, capa, metadados, link de leitura legal — e
cada fonte implementa essa interface do seu jeito, devolvendo sempre o
mesmo formato de livro (`livro_padrao()` em `provedores.py`, o mesmo
objeto no JavaScript do site).

O site chama as APIs públicas direto do navegador (elas aceitam CORS),
então ele funciona hospedado como página estática, sem backend. O
servidor MCP é a peça de estudo do protocolo: roda local, fala
JSON-RPC 2.0 por stdio, só com a biblioteca padrão do Python.

## Rodar e testar o servidor MCP

Sem instalar nada (Python 3.10+):

```bash
cd mcp-server
python3 cliente_teste.py   # sobe o servidor e conversa com ele, imprimindo cada mensagem
python3 servidor_mcp.py    # o servidor em si: espera mensagens JSON no stdin
```

O `cliente_teste.py` faz o papel de um cliente MCP de verdade:
`initialize` → `tools/list` → `listar_provedores` →
`buscar_livros("Machado de Assis")` → `detalhes_livro`. É o melhor
jeito de ver o protocolo acontecendo.

Pra ligar num cliente MCP que aceite servidor local por stdio, o
comando é `python3 /caminho/para/mcp-server/servidor_mcp.py`.

## Adicionar um provedor novo (passo a passo)

1. Em `mcp-server/provedores.py`, crie uma classe herdando de
   `Provedor`, com `nome`, `rotulo` e `descricao`.
2. Implemente `buscar(termo, limite)` e `detalhes(id_livro)`
   devolvendo dicionários de `livro_padrao()` — campos que a fonte
   não tem ficam `None`, a interface trata.
3. Registre a instância no dicionário `PROVEDORES`, no fim do arquivo.
4. No site, crie o objeto equivalente em JavaScript (mesmos métodos,
   mesmo formato) e registre em `PROVEDORES` no `index.html`.
5. Pronto. Grade, ficha, estante e ferramentas MCP enxergam a fonte
   nova sem nenhuma outra mudança. O provedor `ArquivosProprios`
   (pasta `livros-proprios/catalogo.json`) é o exemplo mínimo disso.

Se uma fonte cair, ela não derruba a biblioteca: a busca junta o que
respondeu e reporta o erro da fonte que falhou.

## Contrato de integração de um provedor futuro

Qualquer fonte nova — inclusive uma que hoje não existe — entra pelo
mesmo contrato. Um provedor autorizado precisa fornecer:

- **Interface de busca**: termo → lista de livros no formato padrão
  (título, autores, ano, idiomas, assuntos).
- **Detalhes**: id → ficha completa, com resumo quando houver.
- **Capas**: URL pública da capa, ou `None` (o site desenha capa
  tipográfica).
- **Metadados honestos**: inclusive o status de direitos da obra
  (`dominio_publico`), sem inventar.
- **Autenticação oficial**: se a fonte exigir conta ou chave, que
  seja pelo canal oficial dela (OAuth, chave de API registrada),
  com credenciais fora do código e do repositório.
- **Limites respeitados**: rate limit, cache e User-Agent
  identificável, conforme os termos da fonte.
- **Termos de uso**: a integração precisa estar dentro do que a
  fonte autoriza por escrito. Sem autorização documentada, não entra.

### Nota de planejamento: fontes futuras

A arquitetura foi desenhada pra receber, um dia, qualquer provedor
que ofereça um canal oficial e autorizado de integração — inclusive,
**caso um dia exista autorização ou interface oficial documentada**,
uma integração com a Z-Library entraria por este mesmo contrato,
como qualquer outra fonte. Hoje esse canal não existe: o que há são
APIs não oficiais, scraping e login automatizado, e nada disso entra
neste projeto — sem código, sem stub, sem configuração apontando pra
lá. Se o cenário mudar com autorização oficial por escrito, o
trabalho é só escrever mais uma classe `Provedor`.

## O que foi reaproveitado da arquitetura original — e o que ficou de fora

Da ideia original do projeto, entrou tudo que é técnica e legalmente
permitido:

- ✅ Infraestrutura MCP e comunicação servidor ↔ cliente/site
- ✅ Sistema de pesquisa e exibição de metadados (ficha do livro)
- ✅ Arquitetura modular, provedores independentes e configuráveis
- ✅ Interface independente do provedor utilizado
- ✅ Provedores autorizados fornecendo conteúdo legal

Ficou de fora, de propósito:

- ❌ Download não autorizado de obra com direito autoral, e qualquer
  integração com fonte pirata (API não oficial, scraping, login
  automatizado). Não é limitação técnica — a ponte seria a mesma —
  é que a entrega seria pirataria, e isso o projeto não faz.

## Estrutura

```
biblioteca-mcp/
├── README.md                  <- este arquivo
├── site/
│   └── index.html             <- o site (arquivo único, hospedável em qualquer lugar)
└── mcp-server/
    ├── servidor_mcp.py        <- servidor MCP (JSON-RPC/stdio, só stdlib)
    ├── provedores.py          <- interface de provedor + fontes legais
    ├── cliente_teste.py       <- cliente MCP de teste, imprime o protocolo
    └── livros-proprios/
        └── catalogo.json      <- seus arquivos, catalogados por você
```

## Limitações honestas

- A busca do Gutendex às vezes demora ou não responde; a biblioteca
  mostra o que a outra fonte achou e avisa qual falhou.
- A Open Library é catálogo: nem todo livro tem leitura lá dentro, e
  a ficha aponta pra página original.
- A estante mora no `localStorage` do navegador: trocou de aparelho,
  ela não vai junto. Sem conta, sem sincronização — por enquanto.
