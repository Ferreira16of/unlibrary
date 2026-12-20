#!/usr/bin/env python3
"""
Servidor MCP da UnLibrary — biblioteca digital de domínio público.

O que é MCP, em uma frase: um protocolo (JSON-RPC 2.0) pelo qual um
programa de IA descobre e chama "ferramentas" que outro programa
oferece. Aqui quem oferece é este arquivo; quem chama pode ser um
cliente MCP qualquer (Claude, Muse, seu próprio script...).

Este servidor foi escrito SÓ com a biblioteca padrão do Python, de
propósito: dá pra ler o protocolo inteiro sem caixa-preta de SDK.
O transporte é stdio: o cliente escreve uma mensagem JSON por linha
na entrada padrão e lê uma resposta JSON por linha na saída.

Mensagens que ele entende:
    initialize            -> aperto de mão: quem sou, o que sei fazer
    notifications/initialized -> aviso do cliente, sem resposta
    ping                  -> responde {} (sinal de vida)
    tools/list            -> lista as ferramentas e seus parâmetros
    tools/call            -> executa uma ferramenta

Ferramentas expostas:
    listar_provedores     -> quais fontes legais estão ligadas
    buscar_livros         -> busca num provedor ou em todos
    detalhes_livro        -> ficha completa de um livro

Como rodar:  python3 servidor_mcp.py
Ele fica esperando mensagens no stdin. Pra testar sem cliente MCP,
use o cliente_teste.py que vem junto.
"""

import json
import sys

from provedores import PROVEDORES, buscar_em_todos

# Versão do protocolo MCP que este servidor fala. O cliente manda a
# dele no initialize; respondemos com a nossa e seguimos o jogo.
VERSAO_PROTOCOLO = "2024-11-05"

FERRAMENTAS = [
    {
        "name": "listar_provedores",
        "description": "Lista as fontes legais de livros ligadas na biblioteca (Open Library, Project Gutenberg e arquivos próprios).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "buscar_livros",
        "description": "Busca livros por título ou autor. Sem 'provedor', busca em todas as fontes legais e junta os resultados.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "termo": {"type": "string", "description": "Título, autor ou palavra-chave. Ex.: 'Dom Casmurro', 'Machado de Assis'."},
                "provedor": {
                    "type": "string",
                    "description": "Opcional: 'openlibrary', 'gutenberg' ou 'meus-livros'. Omita pra buscar em todos.",
                },
                "limite": {"type": "integer", "description": "Máximo de resultados por provedor (padrão 8)."},
            },
            "required": ["termo"],
        },
    },
    {
        "name": "detalhes_livro",
        "description": "Devolve a ficha completa de um livro: resumo, assuntos, capa e link de leitura legal quando a fonte oferece.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "provedor": {"type": "string", "description": "'openlibrary', 'gutenberg' ou 'meus-livros'."},
                "id": {"type": "string", "description": "Id do livro dentro do provedor, como veio na busca."},
            },
            "required": ["provedor", "id"],
        },
    },
]


def executar_ferramenta(nome: str, argumentos: dict) -> dict:
    """O coração do servidor: nome da ferramenta -> resultado em dict."""
    if nome == "listar_provedores":
        return {"provedores": [p.ficha() for p in PROVEDORES.values()]}

    if nome == "buscar_livros":
        termo = argumentos["termo"]
        limite = int(argumentos.get("limite", 8))
        provedor = argumentos.get("provedor")
        if provedor:
            if provedor not in PROVEDORES:
                raise ValueError(
                    f"Provedor '{provedor}' não existe. "
                    f"Disponíveis: {', '.join(PROVEDORES)}"
                )
            livros = PROVEDORES[provedor].buscar(termo, limite)
            return {"termo": termo, "provedor": provedor, "total": len(livros), "livros": livros}
        return buscar_em_todos(termo, limite)

    if nome == "detalhes_livro":
        provedor = argumentos["provedor"]
        if provedor not in PROVEDORES:
            raise ValueError(
                f"Provedor '{provedor}' não existe. Disponíveis: {', '.join(PROVEDORES)}"
            )
        return PROVEDORES[provedor].detalhes(str(argumentos["id"]))

    raise ValueError(f"Ferramenta '{nome}' não existe neste servidor.")


def responder(id_mensagem, resultado) -> None:
    """Escreve uma resposta JSON-RPC numa linha só e força a saída."""
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": id_mensagem, "result": resultado},
        ensure_ascii=False,
    ) + "\n")
    sys.stdout.flush()


def responder_erro(id_mensagem, codigo: int, mensagem: str) -> None:
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": id_mensagem,
         "error": {"code": codigo, "message": mensagem}},
        ensure_ascii=False,
    ) + "\n")
    sys.stdout.flush()


def tratar(mensagem: dict) -> None:
    metodo = mensagem.get("method", "")
    id_mensagem = mensagem.get("id")
    params = mensagem.get("params") or {}

    # Notificações não têm id e nunca recebem resposta.
    if id_mensagem is None:
        return

    if metodo == "initialize":
        responder(id_mensagem, {
            "protocolVersion": VERSAO_PROTOCOLO,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "unlibrary", "version": "1.0.0"},
        })
    elif metodo == "ping":
        responder(id_mensagem, {})
    elif metodo == "tools/list":
        responder(id_mensagem, {"tools": FERRAMENTAS})
    elif metodo == "tools/call":
        nome = params.get("name", "")
        argumentos = params.get("arguments") or {}
        try:
            resultado = executar_ferramenta(nome, argumentos)
            # No MCP, o resultado da ferramenta volta como conteúdo de
            # texto; aqui vai o JSON bonitinho pra IA (e pra você) ler.
            responder(id_mensagem, {
                "content": [{
                    "type": "text",
                    "text": json.dumps(resultado, ensure_ascii=False, indent=2),
                }],
                "isError": False,
            })
        except Exception as erro:
            # Erro de ferramenta não derruba o servidor: volta marcado
            # como isError e o cliente decide o que fazer.
            responder(id_mensagem, {
                "content": [{"type": "text", "text": f"Erro: {erro}"}],
                "isError": True,
            })
    else:
        responder_erro(id_mensagem, -32601, f"Método '{metodo}' não suportado.")


def main() -> None:
    # Uma mensagem JSON por linha, até o cliente fechar o cano.
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            tratar(json.loads(linha))
        except json.JSONDecodeError:
            responder_erro(None, -32700, "Mensagem não é JSON válido.")


if __name__ == "__main__":
    main()
