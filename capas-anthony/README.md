# Capas do Anthony

O Anthony está montando as artes e mandando uma a uma. Cada arte recebida
fica guardada aqui como `<slug>.<extensão>` e substitui a capa do livro
no site, no EPUB, no PDF e na imagem OG, sem esticar nem cortar.

Para substituir a próxima:

```bash
python3 lote-lista/substituir_capa.py <slug> <arquivo-da-arte>
```

Depois confira a capa grande e em tamanho de card, publique pelo git
(`python3 lote-lista/publicar.py "Capa nova de <título>"`) e confirme
em produção antes de dizer que entrou.
