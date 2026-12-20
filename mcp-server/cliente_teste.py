#!/usr/bin/env python3
"""
Cliente de teste do servidor MCP da UnLibrary.

Ele faz o papel de um cliente MCP de verdade: sobe o servidor como
subprocesso, conversa em JSON-RPC pelo cano (stdio) e imprime cada
passo. Serve pra você VER o protocolo acontecendo:

    python3 cliente_teste.py

Passos: initialize -> notifications/initialized -> tools/list ->
listar_provedores -> buscar_livros("Machado de Assis") ->
detalhes_livro do primeiro resultado do Gutenberg.
"""

import json
import subprocess
import sys
import os

AQUI = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    servidor = subprocess.Popen(
        [sys.executable, os.path.join(AQUI, "servidor_mcp.py")],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    )
    proximo_id = 0

    def enviar(metodo: str, params: dict | None = None, notificacao: bool = False):
        nonlocal proximo_id
        mensagem = {"jsonrpc": "2.0", "method": metodo}
        if params is not None:
            mensagem["params"] = params
        if not notificacao:
            proximo_id += 1
            mensagem["id"] = proximo_id
        print(f"\n>>> {json.dumps(mensagem, ensure_ascii=False)}")
        servidor.stdin.write(json.dumps(mensagem) + "\n")
        servidor.stdin.flush()
        if notificacao:
            return None
        resposta = json.loads(servidor.stdout.readline())
        print(f"<<< {json.dumps(resposta, ensure_ascii=False)[:1200]}")
        return resposta

    # 1) Aperto de mão
    enviar("initialize", {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "cliente-teste-unlibrary", "version": "1.0.0"},
    })
    enviar("notifications/initialized", notificacao=True)

    # 2) O que este servidor sabe fazer?
    enviar("tools/list")

    # 3) Quais fontes legais estão ligadas?
    enviar("tools/call", {"name": "listar_provedores", "arguments": {}})

    # 4) Busca de verdade, em todos os provedores
    resposta = enviar("tools/call", {
        "name": "buscar_livros",
        "arguments": {"termo": "Machado de Assis", "limite": 3},
    })
    resultado = json.loads(resposta["result"]["content"][0]["text"])
    print(f"\n=== Busca achou {resultado['total']} livros; erros: {resultado.get('erros')} ===")
    for livro in resultado["livros"]:
        print(f"  [{livro['provedor']}] {livro['titulo']} — {', '.join(livro['autores'])}")

    # 5) Ficha completa de um livro do Gutenberg (tem leitura legal)
    do_gutenberg = next((l for l in resultado["livros"] if l["provedor"] == "gutenberg"), None)
    if do_gutenberg:
        enviar("tools/call", {
            "name": "detalhes_livro",
            "arguments": {"provedor": "gutenberg", "id": do_gutenberg["id"]},
        })

    servidor.stdin.close()
    servidor.wait(timeout=10)
    print("\n=== Fim do teste: servidor encerrou limpo. ===")


if __name__ == "__main__":
    main()
