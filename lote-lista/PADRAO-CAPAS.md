# Padrão permanente de capas da UnLibrary

Decidido por Anthony em 2026-12-26: todas as capas, inclusive as que ele
mandou próprias, refeitas neste estilo, e este estilo vale pra sempre.
Referência: O Mercador de Veneza.
Atualizado em 2026-12-27 a pedido dele: **só a cor de fundo varia** —
estrutura e tipografia continuam exatamente iguais em todas.

- 1600×2400, padrão sutil de círculos concêntricos um tom acima do
  fundo, moldura fina creme tingida pela cor do fundo.
- Caixa creme #F8F4E9 central com moldura interna fina.
- Autor em caixa alta espaçada (Archivo), fio curto vermelho embaixo.
- Título serifado pesado grande (Fraunces Black), quebra equilibrada.
- Frase do livro em itálico (Fraunces Itálico), campo `citacao`.
- Ano embaixo, perto da base da caixa; ano negativo como "750 a.C.".
- **Cor de fundo:** paleta editorial profunda de 12 tons — verde
  #15524B (o da referência), vinho #6B2237, azul #1F3A5F, ameixa
  #43284F, terracota #8A3B26, ocre #7A581A, oliva #4A5622, petróleo
  #175263, rosa queimado #7A3348, café #4E3428, ardósia #334155 e
  noite #2B2135. Cada família de gênero tem seu conjunto de cores
  (terror/gótico nos tons noturnos, conto de fadas/infantil nos mais
  quentes, filosofia nos sóbrios etc.) e, dentro da família, o slug
  escolhe o tom de forma determinística: livros vizinhos na grade não
  repetem a cor e o mesmo livro nunca muda de cor entre gerações.
- Gerador: `lote-lista/gerar_capas_padrao.py`. Livro novo entra já neste
  padrão, com a cor da sua família; nenhuma capa de editora, nenhuma
  capa fora do padrão.
