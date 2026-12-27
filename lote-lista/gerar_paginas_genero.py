#!/usr/bin/env python3
"""Gera as páginas de gênero da UnLibrary (indexáveis).

Fonte de verdade: site/catalogo.json (400 livros). Cada livro entra em
exatamente um gênero desta taxonomia editorial: os valores crus de
`genero` no catálogo são muitos e alguns têm um livro só, então aqui
eles são agrupados em prateleiras que um leitor reconhece (romances
clássicos, terror e horror, fábulas...). Nenhuma prateleira fica fina:
a menor tem 5 livros, com texto editorial próprio.

Saídas:
  site/generos.html            índice dos gêneros
  site/genero/<slug>.html      página de cada gênero
  site/sitemap.xml             estendido (nunca remove URL existente)

Uso: python3 lote-lista/gerar_paginas_genero.py [--raiz <repo>] [--data AAAA-MM-DD]
Idempotente: mesmos dados, mesmos arquivos.
"""
import argparse
import html
import json
import re
import unicodedata
from pathlib import Path

BASE = "https://unlib.vercel.app"
EMAIL = "envios.unlibrary@outlook.com"
META_VERIFICACAO = "D_zBtfDTcrhJIURleDHkSQRISozygxSeMiE0jfKStW8"
META_ADSENSE = "ca-pub-8923037253221093"

# slug -> (valores de `genero` no catálogo que entram na prateleira)
TAXONOMIA = {
    "romances-classicos": ["Romance", "Romance indianista",
        "Romance abolicionista", "Romance histórico", "Romance psicológico",
        "Romance epistolar", "Romance — rapsódia", "Romance — diário",
        "Romance de cavalaria e humor"],
    "aventura": ["Romance de aventura", "Aventura", "Romance infantojuvenil"],
    "policial-e-misterio": ["Romance policial", "Contos policiais", "Mistério"],
    "terror-e-horror": ["Conto de terror", "Conto de horror",
        "Conto de horror cósmico", "Terror cósmico", "Romance gótico"],
    "ficcao-cientifica": ["Ficção científica"],
    "fantasia": ["Fantasia"],
    "contos": ["Conto", "Contos", "Conto / novela curta"],
    "contos-de-fadas": ["Conto de fadas", "Conto de fadas sombrio"],
    "fabulas": ["Fábula", "Fábula política", "Infantil — fábulas"],
    "poesia": ["Poesia", "Poesia épica", "Poema épico", "Poesia narrativa",
        "Poesia em prosa", "Poesia satírica", "Poesia (trecho de teatro)",
        "Epopeia"],
    "teatro": ["Teatro", "Teatro (trecho)", "Teatro em verso",
        "Teatro — auto", "Teatro — comédia", "Teatro — drama",
        "Teatro — farsa", "Tragédia", "Comédia"],
    "filosofia": ["Filosofia", "Filosofia política", "Filosofia (trecho)",
        "Poema filosófico", "Autobiografia / filosofia",
        "Autobiografia e filosofia", "Esoterismo e filosofia hermética",
        "Doutrina espírita"],
    "novelas": ["Novela", "Novela romântica", "Novela filosófica"],
    "ensaio-e-ideias": ["Ensaio", "Ensaio — educação",
        "Ensaio — história e reportagem", "Estratégia", "Autoajuda clássica",
        "Autoajuda e prosperidade", "Desenvolvimento pessoal",
        "Tratado clássico", "Panfleto político", "Carta / ensaio pessoal",
        "Carta — relato", "Sermão", "Sátira", "Psicanálise / ensaio",
        "Literatura apocalíptica"],
}

# Texto editorial da casa, um por gênero. {n} = nº de livros da prateleira.
EDITORIAL = {
"romances-classicos": {
 "nome": "Romances clássicos",
 "lede": "A prateleira maior da casa: {n} romances que atravessaram séculos porque continuam falando de ciúme, dinheiro, família e das histórias que a gente conta pra si mesmo.",
 "descricao": "{n} romances clássicos pra baixar em EPUB e PDF ou enviar ao Kindle: Dom Casmurro, Os Maias, O Cortiço, Crime e Castigo e mais, com ortografia atual.",
 "texto": [
  "Romance clássico não é sinônimo de livro difícil. É o livro que sobrou depois que a moda passou: Machado de Assis dissecando o ciúme de Bentinho, Eça de Queiroz expondo a Lisboa burguesa, Aluísio Azevedo mostrando o cortiço como um organismo vivo. Nesta prateleira estão {n} títulos, do Dom Quixote de Cervantes (1605), que inventou o romance moderno rindo dos livros de cavalaria, ao Macunaíma de Mário de Andrade (1928), que desmontou o herói brasileiro com a língua da rua.",
  "O Brasil ocupa o centro da estante: são dez romances de Machado, sete de José de Alencar nesta prateleira, do indianismo de Iracema e O Guarani ao romance urbano de Senhora e Lucíola, quatro de Lima Barreto e a São Paulo de Mário de Andrade. Ao redor, a Europa do século XIX em peso (Tolstói, Dostoiévski, Flaubert, Dickens, Jane Austen) e o romance de formação, o histórico e o psicológico, cada um com a ficha completa na página do livro.",
  "Como ler: não precisa começar pelo maior. Helena e Iaiá Garcia mostram o Machado romântico em poucas páginas; O primo Basílio entra direto no adultério e na chantagem; Crime e Castigo prende como um policial em que o culpado é conhecido desde o início. Todas as edições da casa trazem a ortografia atualizada, então o texto de 1899 lê com a grafia de hoje, sem nota de rodapé a cada linha."],
 "comecar": [("dom-casmurro", "O enigma que o Brasil discute há mais de um século: Capitu traiu ou não traiu? Comece pelo narrador, não pela resposta."),
             ("o-primo-basilio", "Adultério, chantagem e uma criada que sabe demais: o Eça mais tenso, capítulo a capítulo."),
             ("o-cortico", "O romance naturalista brasileiro em estado puro: o cortiço inteiro como personagem.")],
 "faq": [("Qual romance clássico ler primeiro?", "Dom Casmurro, se você quer o livro mais discutido da literatura brasileira; Helena, se prefere começar curto e romântico; O primo Basílio, se quer tensão desde o primeiro capítulo. Os três estão nesta prateleira com página própria, sinopse e temas."),
         ("Os romances estão com a ortografia antiga?", "Não. As edições da UnLibrary atualizam a ortografia para a grafia de hoje. A obra é a mesma; o que muda é você não tropeçar em palavra escrita de outro jeito a cada página."),
         ("Posso baixar os romances em EPUB e PDF?", "Sim. Cada livro tem EPUB e PDF pra baixar e envio direto ao Kindle a partir da página do livro ou do acervo, depois de entrar na sua conta.")],
 "vizinhos": ["novelas", "contos", "aventura", "policial-e-misterio"]},
"aventura": {
 "nome": "Aventura",
 "lede": "Vingança de vinte anos, baleia branca, volta ao mundo em oitenta dias: {n} livros em que a história não deixa você largar o capítulo no meio.",
 "descricao": "{n} clássicos de aventura em EPUB e PDF: O Conde de Monte Cristo, Os Três Mosqueteiros, Moby Dick, Júlio Verne e mais, com ortografia atual.",
 "texto": [
  "A aventura clássica nasceu no folhetim, o capítulo publicado no jornal pra vender o número seguinte. Por isso Alexandre Dumas escreve como quem precisa do seu retorno amanhã: O Conde de Monte Cristo (1844) é uma vingança calculada por vinte anos, e Os Três Mosqueteiros transforma capa e espada em ritmo de série. Júlio Verne, com quatro livros nesta prateleira, fez o outro movimento: pegou a ciência do século XIX e a pôs pra viajar, ao centro da Terra, sob o mar e ao redor do mundo em oitenta dias.",
  "Nem tudo aqui é pressa. Moby Dick, de Herman Melville (1851), é a caçada à baleia branca e, ao mesmo tempo, uma enciclopédia obsessiva do mar; O Chamado da Selva, de Jack London, troca o herói humano por um cão que reaprende o instinto. Na ponta infantojuvenil, O Jardim Secreto, Heidi e Beleza Negra mostram a aventura em escala íntima: um jardim trancado, uma montanha, um cavalo contando a própria vida.",
  "São {n} livros de nove autores, publicados entre 1844 e 1911. Se a ideia é um livro longo que se lê rápido, Monte Cristo é a escolha da casa; se é ler com criança ou adolescente, comece por A Volta ao Mundo em 80 Dias ou Heidi. Todos com ortografia atualizada, em EPUB, PDF e envio ao Kindle."],
 "comecar": [("o-conde-de-monte-cristo", "A vingança mais bem planejada da literatura: longo, mas cada capítulo paga o próximo."),
             ("a-volta-ao-mundo-em-80-dias", "Verne no modo relógio: uma aposta, um prazo e o planeta inteiro no caminho."),
             ("o-jardim-secreto", "A aventura quieta: uma menina, uma casa fechada e um jardim que volta à vida.")],
 "faq": [("Qual o melhor livro de aventura pra começar?", "O Conde de Monte Cristo, se você topa um calhamaço que anda rápido; A Volta ao Mundo em 80 Dias, se quer o clássico curto e direto. Os dois têm página completa aqui, com sinopse sem spoiler do final."),
         ("Tem aventura pra criança e adolescente?", "Tem: Heidi, O Jardim Secreto, Beleza Negra, O Vento nos Salgueiros e As Crianças da Ferrovia estão nesta prateleira, na faixa infantojuvenil do acervo."),
         ("Júlio Verne está completo aqui?", "Estão quatro dos mais lidos: A Ilha Misteriosa, A Volta ao Mundo em 80 Dias, Viagem ao Centro da Terra e Vinte Mil Léguas Submarinas, todos em edição da casa com ortografia atual.")],
 "vizinhos": ["fantasia", "romances-classicos", "ficcao-cientifica", "contos-de-fadas"]},
"policial-e-misterio": {
 "nome": "Policial e mistério",
 "lede": "Sherlock Holmes, Padre Brown e Arsène Lupin na mesma prateleira: {n} casos pra resolver antes do detetive, sem pular pro final.",
 "descricao": "{n} clássicos policiais em EPUB e PDF: Sherlock Holmes, Padre Brown e Arsène Lupin, com ortografia atual e envio ao Kindle.",
 "texto": [
  "O policial clássico é um jogo de regras claras: o crime acontece, as pistas estão na página e o detetive enxerga o que o leitor viu sem perceber. Arthur Conan Doyle fixou o modelo com Sherlock Holmes, e os quatro livros dele nesta prateleira cobrem o arco inteiro: Um Estudo em Vermelho (1887) apresenta Holmes e Watson, O Signo dos Quatro complica o método, O Cão dos Baskervilles mistura lenda e lógica num pântano inglês, e O Vale do Medo fecha a série com uma sociedade secreta.",
  "Os outros dois autores viram o jogo pelo avesso. G. K. Chesterton põe um padre baixinho e distraído, o Padre Brown, pra resolver crimes entendendo a alma do criminoso, não só a pegada no tapete. Maurice Leblanc faz o contrário do detetive: Arsène Lupin é o ladrão cavalheiro, e o prazer está em torcer por quem foge. São {n} livros, três autores, três jeitos de esconder a verdade à vista de todos.",
  "Pra quem lê policial hoje, vale notar o que esses livros inventaram: a dupla detetive e narrador, o crime em ambiente fechado, o vilão que volta. Comece por Um Estudo em Vermelho se quer a origem; por O Cão dos Baskervilles se quer o romance mais redondo; por Padre Brown se prefere contos curtos com virada moral."],
 "comecar": [("um-estudo-em-vermelho", "Onde Holmes e Watson se conhecem: o molde de todo policial que veio depois."),
             ("o-cao-dos-baskervilles", "Um cão infernal, um pântano e a lógica contra a lenda. O Holmes mais famoso."),
             ("a-inocencia-do-padre-brown", "Contos curtos em que o detetive é um padre e a pista decisiva é a natureza humana.")],
 "faq": [("Por qual Sherlock Holmes começar?", "Um Estudo em Vermelho é o primeiro e apresenta a dupla; O Cão dos Baskervilles funciona sozinho e é o mais tenso. A ordem de leitura está indicada na página de cada livro."),
         ("Tem conto policial curto aqui?", "Tem: A Inocência do Padre Brown e Arsène Lupin, Ladrão de Casaca são coletâneas de casos curtos, bons pra ler um por noite."),
         ("A coleção Quem matou? é a mesma coisa?", "Não. Quem matou? é uma coleção montada à mão pela casa; esta página é o gênero inteiro no acervo, com os {n} livros e o caminho de leitura entre eles.")],
 "vizinhos": ["romances-classicos", "terror-e-horror", "contos", "novelas"]},
"terror-e-horror": {
 "nome": "Terror e horror",
 "lede": "Poe, Lovecraft, Frankenstein e Drácula: {n} histórias pra ler com a luz acesa e a porta conferida duas vezes.",
 "descricao": "{n} clássicos de terror e horror em EPUB e PDF: Poe, Lovecraft, Frankenstein, Drácula e O Morro dos Ventos Uivantes, com ortografia atual.",
 "texto": [
  "O terror clássico não depende de susto barato: depende de uma ideia que não sai da cabeça. Edgar Allan Poe, com seis contos nesta prateleira, inventou o narrador que confessa o crime enquanto jura que está lúcido, em O Gato Preto e O Barril de Amontillado, e o suplício contado minuto a minuto em O Poço e o Pêndulo. Um século depois, H. P. Lovecraft trocou o fantasma pelo cosmos indiferente: em A Cor Que Caiu do Espaço e O Horror de Dunwich, o medo é descobrir que o universo não liga pra nós.",
  "No romance gótico, o monstro tem nome e biografia. Frankenstein, de Mary Shelley (1818), é a criatura pedindo ao criador que responda pelo que fez; Drácula, de Bram Stoker (1897), monta o vampiro moderno em cartas e diários; O Morro dos Ventos Uivantes, de Emily Brontë, faz da casa e da charneca um personagem que assombra duas gerações. São {n} livros de cinco autores, de 1818 a 1929, e dá pra atravessar o gênero inteiro numa semana de noites curtas.",
  "Se você nunca leu terror antigo, comece curto: O Gato Preto tem poucas páginas e o final mais citado do gênero. Se quer o medo cósmico, A Música de Erich Zann é a porta de entrada mais elegante de Lovecraft. E se a ideia é um romance pra devorar, Drácula continua imbatível no ritmo de folhetim."],
 "comecar": [("o-gato-preto", "Poe em poucas páginas: um narrador que se entrega a cada frase. O conto de terror perfeito pra começar."),
             ("frankenstein", "O monstro que fala melhor que o criador. O romance que fundou a ficção científica e o gótico ao mesmo tempo."),
             ("a-musica-de-erich-zann", "Lovecraft sem excesso: uma janela, uma viola e algo do outro lado que não devia entrar.")],
 "faq": [("Qual o conto de terror mais famoso da prateleira?", "O Gato Preto e A Máscara da Morte Rubra, de Poe, disputam o posto. Os dois são curtos e estão em edição da casa com ortografia atualizada."),
         ("Frankenstein e Drácula são terror ou romance?", "Os dois: são romances góticos, a forma longa do terror clássico. Por isso estão aqui, junto dos contos de Poe e Lovecraft, e não na prateleira de romances."),
         ("Lovecraft tem quantos livros aqui?", "Nove, do horror cósmico de A Cor Que Caiu do Espaço aos contos de cidadezinha amaldiçoada como O Quadro na Casa. A novela A Sombra sobre Innsmouth fica nas novelas, pelo formato.")],
 "vizinhos": ["policial-e-misterio", "ficcao-cientifica", "novelas", "contos"]},
"ficcao-cientifica": {
 "nome": "Ficção científica",
 "lede": "Antes das naves, havia uma pergunta: e se? {n} livros fundadores, de H. G. Wells ao romance que inspirou 1984.",
 "descricao": "{n} clássicos fundadores da ficção científica em EPUB e PDF: A Máquina do Tempo, A Guerra dos Mundos, O Homem Invisível e Nós, com ortografia atual.",
 "texto": [
  "A ficção científica moderna cabe, no começo, numa prateleira curta. H. G. Wells publicou em quatro anos os livros que definiram o gênero: A Máquina do Tempo (1895) inventou a viagem no tempo como ideia séria, A Ilha do Dr. Moreau (1896) perguntou onde termina o animal e começa o homem, O Homem Invisível (1897) mostrou o poder sem rosto virando loucura, e A Guerra dos Mundos (1898) pôs a Inglaterra vitoriana do lado dos invadidos. Quatro dos {n} livros daqui são dele, e nenhum envelheceu na pergunta, só no cenário.",
  "O quinto é Nós, de Ievguêni Zamiátin (1924), o romance russo que imaginou o Estado que vigia tudo, numera as pessoas e proíbe a imaginação. É a fonte direta de Admirável Mundo Novo, de Huxley, e de 1984, de Orwell, que também está no acervo da casa. Ler Nós depois de Wells mostra o gênero mudando de eixo: da máquina que o homem inventa para o sistema que inventa o homem.",
  "São leituras curtas e diretas, boas pra quem quer conhecer a origem sem maratona. Comece por A Máquina do Tempo se quer o clássico absoluto; por A Guerra dos Mundos se quer ritmo; por Nós se o seu interesse é distopia. Todos em EPUB, PDF e envio ao Kindle, com a ortografia de hoje."],
 "comecar": [("a-maquina-do-tempo", "O livro que inventou a viagem no tempo: curto, estranho e ainda perturbador no final."),
             ("a-guerra-dos-mundos", "A invasão marciana que ensinou o mundo a imaginar o fim da civilização."),
             ("nos", "A distopia original: o Estado de vidro que inspirou Orwell e Huxley.")],
 "faq": [("Qual o primeiro livro de ficção científica pra ler?", "A Máquina do Tempo, de H. G. Wells (1895). É curto, apresenta o gênero inteiro e se lê numa tarde."),
         ("1984 está nesta prateleira?", "1984 está no acervo da casa como romance; aqui fica Nós, de Zamiátin, o romance de 1924 que inspirou Orwell. Ler os dois em sequência mostra a ideia nascendo e amadurecendo."),
         ("Frankenstein não é ficção científica?", "É também, e muita gente o considera o primeiro do gênero. Na organização da casa ele fica em terror e horror, pelo romance gótico; a página do livro indica os dois caminhos.")],
 "vizinhos": ["terror-e-horror", "aventura", "fantasia", "filosofia"]},
"fantasia": {
 "nome": "Fantasia",
 "lede": "Alice, Peter Pan, Oz e Pinóquio antes dos filmes: {n} mundos inventados que continuam mais estranhos e mais bonitos no papel.",
 "descricao": "{n} clássicos de fantasia em EPUB e PDF: Alice no País das Maravilhas, Peter Pan, O Mágico de Oz, Pinóquio e mais, com ortografia atual.",
 "texto": [
  "A fantasia clássica nasceu como literatura infantil e nunca foi só isso. Lewis Carroll fez Alice cair numa toca e discutir lógica com um gato que some; J. M. Barrie inventou Peter Pan, o menino que recusa crescer, e com ele a Terra do Nunca; L. Frank Baum pôs uma menina do Kansas numa estrada de tijolos amarelos. São livros que os filmes resumiram, e que no texto guardam o humor, o absurdo e a melancolia que a tela costuma limar.",
  "Nesta prateleira de {n} títulos, George MacDonald aparece como o avô do gênero, com A Princesa e o Goblin e A Princesa Leve, os livros que Tolkien e C. S. Lewis liam. Edith Nesbit, com três títulos, inventou a fantasia doméstica: crianças comuns, um amuleto, e a magia bagunçando a casa. Completam o mapa As Aventuras de Pinóquio, de Carlo Collodi, bem mais áspero que a versão animada, O Quebra-Nozes, de E. T. A. Hoffmann, e a viagem de Nils Holgersson sobre a Suécia nas costas de um ganso.",
  "Pra ler com criança, comece por O Mágico de Oz ou Peter Pan. Pra ler sozinho, Alice Através do Espelho é um jogo de xadrez disfarçado de sonho, e Pinóquio surpreende quem só conhece o desenho. Todas as edições com ortografia atualizada, em EPUB, PDF e Kindle."],
 "comecar": [("alice-no-pais-das-maravilhas", "O absurdo com lógica própria: o livro que os filmes nunca conseguiram copiar inteiro."),
             ("peter-pan", "A Terra do Nunca no texto original, mais engraçada e mais triste que no cinema."),
             ("o-magico-de-oz", "A estrada de tijolos amarelos e o mágico que não era nada do que prometia.")],
 "faq": [("Alice tem dois livros aqui?", "Tem: Alice no País das Maravilhas (1865) e Alice Através do Espelho (1871), os dois de Lewis Carroll, em edição da casa."),
         ("Pinóquio é igual ao filme?", "Não. O Pinóquio de Collodi é mais travesso, mais castigado e mais engraçado que a versão animada. Vale ler o original, que está nesta prateleira."),
         ("Fantasia e conto de fadas são a mesma prateleira?", "Não. Conto de fadas é a tradição oral recolhida por Grimm, Andersen e Perrault; fantasia é o mundo inventado por um autor, como Oz e a Terra do Nunca. As duas prateleiras se conversam e estão ligadas aqui embaixo.")],
 "vizinhos": ["contos-de-fadas", "aventura", "fabulas", "ficcao-cientifica"]},
"contos": {
 "nome": "Contos",
 "lede": "{n} contos e coletâneas pra ler um por noite: Machado afiando a ironia, Kafka virando pesadelo e Lobato contando o Brasil do interior.",
 "descricao": "{n} contos clássicos em EPUB e PDF: Machado de Assis, Kafka, Poe, Monteiro Lobato e mais, com ortografia atual e envio ao Kindle.",
 "texto": [
  "O conto é a forma da precisão: poucas páginas, nenhum desperdício e um final que reorganiza tudo o que veio antes. Machado de Assis é o maior nome da prateleira, com dezesseis títulos entre coletâneas como Papéis Avulsos e Histórias sem Data e contos avulsos que viraram referência, como O Alienista, que fica nas novelas pelo tamanho. É em Papéis Avulsos que está O Espelho, a teoria de que cada pessoa tem duas almas, uma que olha de dentro e outra de fora.",
  "Monteiro Lobato, com quinze títulos, traz o outro Brasil: o do interior, do caboclo, do medo e da esperteza, em contos de Urupês e das coletâneas seguintes. Ao redor, o conto europeu e americano em estado puro: Kafka transformando burocracia e família em pesadelo em O Veredicto e Um Artista da Fome, Charlotte Perkins Gilman fazendo de um papel de parede amarelo um dos textos mais citados do feminismo, e Andersen fora dos contos de fadas, com A Pequena Vendedora de Fósforos.",
  "São {n} títulos de quinze autores, de 1717 a 1928. A vantagem da prateleira é prática: cada conto se lê numa sentada, e a página de cada livro indica o tempo estimado de leitura. Comece por Papéis Avulsos se quer Machado no auge; por O Papel de Parede Amarelo se quer um conto só, curto e inesquecível."],
 "comecar": [("papeis-avulsos", "A coletânea do Machado maduro, com O Espelho e a ironia no ponto mais alto."),
             ("o-papel-de-parede-amarelo", "Um quarto, um papel de parede e uma narradora que ninguém escuta. Curto e devastador."),
             ("o-veredicto", "Kafka em poucas páginas: um pai, um filho e uma sentença que cai como um raio.")],
 "faq": [("Qual coletânea de contos ler primeiro?", "Papéis Avulsos, de Machado de Assis. É a coletânea mais famosa da literatura brasileira e cada conto funciona sozinho."),
         ("Conto e novela são a mesma coisa?", "Não. O conto resolve uma situação em poucas páginas; a novela desenvolve um arco maior, entre o conto e o romance. Por isso A Metamorfose e O Alienista ficam na prateleira de novelas."),
         ("Dá pra ler um conto por dia aqui?", "Dá, e a página de cada livro mostra o tempo estimado de leitura. A maioria dos contos avulsos desta prateleira se lê em menos de meia hora.")],
 "vizinhos": ["novelas", "romances-classicos", "contos-de-fadas", "terror-e-horror"]},
"contos-de-fadas": {
 "nome": "Contos de fadas",
 "lede": "Grimm, Andersen e Perrault sem a versão açucarada: {n} contos com floresta, lobo, madrasta e final que nem sempre abraça.",
 "descricao": "{n} contos de fadas clássicos em EPUB e PDF: Grimm, Andersen e Perrault nas versões originais, com ortografia atual.",
 "texto": [
  "Antes de virar desenho animado, o conto de fadas era história contada em voz alta, com fome, floresta e castigo. Charles Perrault publicou os dele em 1697, na França de Luís XIV, e já trazia Barba Azul e o Chapeuzinho Vermelho em que o lobo vence. Um século depois, os irmãos Grimm recolheram as versões alemãs da tradição oral, e Hans Christian Andersen, na Dinamarca, inventou contos próprios, com uma tristeza que os outros dois não tinham: A Pequena Sereia e O Soldadinho de Chumbo não terminam em casamento.",
  "Nesta prateleira estão os três autores e só eles: quinze contos dos Grimm, treze de Andersen e nove de Perrault, {n} no total, publicados entre 1694 e 1845. Dá pra comparar a mesma história em duas tradições, como a Bela Adormecida de Perrault e a dos Grimm, ou os dois Chapeuzinhos, e perceber o que cada época achava que uma criança devia ouvir.",
  "Pra ler com criança, A Princesa e a Ervilha, O Patinho Feio e Os Músicos de Bremen funcionam em qualquer idade. Pra ler sozinho, Barba Azul e Os Sapatinhos Vermelhos mostram o lado sombrio do gênero. A coleção Contos de fadas, montada à mão pela casa, reúne a mesma prateleira em formato de coleção; aqui o recorte é o gênero, com o caminho entre os três autores."],
 "comecar": [("a-pequena-sereia", "Andersen sem final açucarado: o conto de amor e sacrifício que o desenho suavizou."),
             ("chapeuzinho-vermelho", "A versão dos Grimm, com caçador e barriga do lobo. Compare com a de Perrault, também aqui."),
             ("o-patinho-feio", "O conto mais conhecido de Andersen, e o mais pessoal: rejeição, inverno e voo.")],
 "faq": [("Os contos de fadas aqui são as versões originais?", "São as versões de Perrault (1697), dos irmãos Grimm e de Andersen, com a ortografia atualizada. O enredo é o original, inclusive os finais que os desenhos mudaram."),
         ("Qual a diferença entre Grimm, Andersen e Perrault?", "Perrault escreveu pra corte francesa, com moral no fim; os Grimm recolheram a tradição oral alemã; Andersen inventou os próprios contos, com melancolia e objetos que falam. Os três estão nesta prateleira."),
         ("Conto de fadas é só pra criança?", "Não. Barba Azul, Os Sapatinhos Vermelhos e A Rainha da Neve são lidos e estudados por adultos há dois séculos. A página de cada conto indica a idade sugerida.")],
 "vizinhos": ["fantasia", "fabulas", "contos", "aventura"]},
"fabulas": {
 "nome": "Fábulas",
 "lede": "Bicho falando, moral no fim e uma página por história: {n} fábulas de Esopo a Orwell, passando pelo Sítio do Picapau Amarelo.",
 "descricao": "{n} fábulas clássicas em EPUB e PDF: Monteiro Lobato, Esopo, O Pequeno Príncipe e A Revolução dos Bichos, com ortografia atual.",
 "texto": [
  "A fábula é a forma mais antiga desta casa: Esopo contava as dele na Grécia do século VI a.C., e a estrutura não mudou, um animal com defeito humano, uma situação curta e uma moral que dispensa explicação. Quem traduziu isso pro Brasil foi Monteiro Lobato, com vinte e oito títulos nesta prateleira: A Cigarra e a Formiga, O Lobo e o Cordeiro, A Galinha dos Ovos de Ouro e as Fábulas de Narizinho, em que a moral é discutida pela turma do Sítio, com Dona Benta contando e o Visconde discordando.",
  "Os outros dois nomes mostram até onde a forma alcança. A Revolução dos Bichos, de George Orwell (1945), é uma fábula política sobre poder e propaganda, com porcos no lugar de ditadores. O Pequeno Príncipe, de Antoine de Saint-Exupéry (1943), usa o encontro com a raposa e a rosa pra falar de amizade e perda, e virou um dos livros mais traduzidos do mundo. São {n} títulos, do século VI a.C. a 1945.",
  "É a prateleira mais rápida da casa: quase tudo se lê em minutos, o que a torna ideal pra ler com criança antes de dormir ou pra atravessar um clássico por dia. Comece pelas Fábulas de Narizinho se quer o Lobato completo; por A Revolução dos Bichos se quer a fábula adulta mais famosa do século XX."],
 "comecar": [("fabulas-de-narizinho", "Dona Benta conta, a turma do Sítio comenta e a moral vira conversa. O Lobato fabulista inteiro."),
             ("a-revolucao-dos-bichos", "A fábula política de Orwell: animais no poder e a frase que todo mundo cita."),
             ("o-pequeno-principe", "A raposa, a rosa e o essencial invisível aos olhos, no texto completo.")],
 "faq": [("Fábula é só pra criança?", "Não. A Revolução dos Bichos e O Pequeno Príncipe são fábulas lidas por adultos no mundo inteiro. As de Lobato funcionam nas duas idades, porque a moral é debatida pelos personagens."),
         ("Quem escreveu as fábulas mais antigas?", "Esopo, na Grécia antiga. As histórias dele foram recontadas por La Fontaine, por Lobato e por meio mundo; aqui você lê a versão de Lobato e a coletânea de Esopo."),
         ("Quanto tempo leva pra ler uma fábula?", "Minutos. A maioria dos títulos desta prateleira se lê em menos de dez minutos, e a página de cada um indica o tempo estimado.")],
 "vizinhos": ["contos-de-fadas", "fantasia", "contos", "ensaio-e-ideias"]},
"poesia": {
 "nome": "Poesia",
 "lede": "De Homero a Fernando Pessoa: {n} livros de poesia, da epopeia que fundou o Ocidente ao soneto que cabe num bolso.",
 "descricao": "{n} clássicos de poesia em EPUB e PDF: Os Lusíadas, A Divina Comédia, Ilíada, Odisseia, Mensagem e mais, com ortografia atual.",
 "texto": [
  "A poesia é a prateleira mais longa no tempo: começa com a Ilíada e a Odisseia, de Homero, por volta do século VIII a.C., passa pela Eneida de Virgílio e pela Divina Comédia de Dante, que desenhou o inferno, o purgatório e o paraíso que o imaginário ocidental usa até hoje, e chega a Mensagem, de Fernando Pessoa (1934), o único livro que ele publicou em vida. No meio, Os Lusíadas, de Camões (1572), a epopeia portuguesa das navegações, com o Adamastor esperando no Cabo das Tormentas.",
  "O Brasil e Portugal ocupam boa parte dos {n} títulos: a Lira dos Vinte Anos, de Álvares de Azevedo; O Navio Negreiro e Espumas Flutuantes, de Castro Alves; a Canção do Exílio, de Gonçalves Dias; Marília de Dirceu, de Tomás Antônio Gonzaga; Broquéis e Faróis, de Cruz e Sousa, o simbolismo brasileiro em estado puro; e Pau Brasil, de Oswald de Andrade, o modernismo em versos curtos. Tem ainda O Corvo, de Poe, na forma de poesia narrativa, e O Profeta, de Khalil Gibran, em prosa poética.",
  "Poesia se lê diferente: um poema por vez, em voz alta se der. Comece por um livro curto, como Canção do Exílio ou Via Láctea e outros poemas, de Olavo Bilac; deixe a Divina Comédia e Os Lusíadas pra leitura com calma, canto a canto, que as edições da casa trazem completos e com a ortografia de hoje."],
 "comecar": [("os-lusiadas", "A epopeia de Camões completa, canto a canto, com ortografia atualizada."),
             ("cancao-do-exilio", "O poema brasileiro mais decorado de todos, no livro de Gonçalves Dias."),
             ("mensagem", "Fernando Pessoa recontando Portugal em versos: curto, denso e inesgotável.")],
 "faq": [("Por onde começar a ler poesia clássica?", "Por um livro curto e direto: Canção do Exílio, de Gonçalves Dias, ou Via Láctea e outros poemas, de Bilac. Depois, Mensagem, de Pessoa. As epopeias longas pedem leitura por partes."),
         ("A Divina Comédia está completa aqui?", "Está: Inferno, Purgatório e Paraíso, além da edição completa em um volume só. Os quatro títulos estão nesta prateleira."),
         ("Os Lusíadas estão com ortografia atual?", "Estão. A edição da casa atualiza a grafia sem mexer nos versos, então dá pra ler Camões sem dicionário de português antigo ao lado.")],
 "vizinhos": ["teatro", "romances-classicos", "filosofia", "contos"]},
"teatro": {
 "nome": "Teatro",
 "lede": "Shakespeare, Sófocles, Gil Vicente e Martins Pena: {n} peças pra ler como quem assiste, com o palco montado na cabeça.",
 "descricao": "{n} clássicos de teatro em EPUB e PDF: Hamlet, Édipo Rei, Antígona, Fausto, Auto da Barca do Inferno e mais, com ortografia atual.",
 "texto": [
  "O teatro clássico foi escrito pra ser dito em voz alta, e ler a peça é montar o palco por conta própria. Shakespeare domina a prateleira com dez títulos, da tragédia de Hamlet, Macbeth, Otelo e Rei Lear à comédia de Sonho de uma Noite de Verão e A Megera Domada, passando pelo Mercador de Veneza e por Romeu e Julieta. É dele a frase mais citada da língua inglesa, e o trecho Ser ou Não Ser tem página própria aqui na casa.",
  "Antes dele, a Grécia inventou a forma: Antígona e Édipo Rei, de Sófocles, e Medeia, de Eurípides, são as tragédias que definiram o que é um herói encurralado pelo destino, escritas no século V a.C. e encenadas até hoje. Em português, Gil Vicente funda o teatro com o Auto da Barca do Inferno e as farsas; Martins Pena cria a comédia de costumes brasileira com O Noviço; e Oswald de Andrade fecha o arco com O Rei da Vela, o modernismo no palco. No meio, o Fausto de Goethe, a peça-poema sobre o pacto que virou mito universal.",
  "São {n} peças de onze autores, de 441 a.C. a 1933. Pra começar, Romeu e Julieta ou Sonho de uma Noite de Verão entram fácil; Antígona é curta e continua atual em qualquer discussão sobre lei e consciência. Todas com ortografia atualizada, em EPUB, PDF e Kindle."],
 "comecar": [("hamlet", "O príncipe que pensa demais: a tragédia mais estudada e encenada do mundo."),
             ("antigona", "Sófocles em poucas páginas: a lei da cidade contra a lei da consciência."),
             ("auto-da-barca-do-inferno", "Gil Vicente julgando a sociedade portuguesa numa barca. O teatro em português começa aqui.")],
 "faq": [("Qual peça de Shakespeare ler primeiro?", "Romeu e Julieta, pela história conhecida, ou Sonho de uma Noite de Verão, pela comédia. Hamlet é o maior, mas pede mais fôlego; os dez títulos dele estão nesta prateleira."),
         ("Teatro se lê ou só se assiste?", "Lê-se, e muito bem: as edições da casa trazem as rubricas e a ortografia atualizada, então a cena se monta na leitura. Depois, assistir à peça vira outra experiência."),
         ("Tem teatro brasileiro aqui?", "Tem: O Noviço, de Martins Pena, a comédia de costumes do século XIX, e O Rei da Vela, de Oswald de Andrade, o marco do teatro modernista brasileiro.")],
 "vizinhos": ["poesia", "filosofia", "romances-classicos", "contos"]},
"filosofia": {
 "nome": "Filosofia",
 "lede": "Platão, Epicteto, Nietzsche e Lao-Tsé na mesma conversa: {n} livros pra pensar devagar, um capítulo por vez.",
 "descricao": "{n} clássicos de filosofia em EPUB e PDF: Platão, Meditações de Marco Aurélio, Nietzsche, Tao Te King e mais, com ortografia atual.",
 "texto": [
  "Filosofia clássica não é tratado empoeirado: é gente tentando responder, sem atalho, como viver e o que é verdade. Platão abre a prateleira com sete títulos, dos diálogos em que Sócrates desmonta certezas, como Apologia de Sócrates e Críton, ao Banquete, sobre o amor, e à República, com o mito da caverna, que também tem página própria aqui. Aristóteles entra com a Ética a Nicômaco, o livro que inventou a pergunta sobre a vida boa.",
  "O estoicismo é o fio mais prático da estante: o Manual de Epicteto, as Meditações de Marco Aurélio, o imperador que escrevia pra si mesmo, e Sobre a Brevidade da Vida, de Sêneca, são os livros que o mundo redescobriu como manual de calma. Do outro lado, Nietzsche, com oito títulos, demole as certezas em Assim Falou Zaratustra, Além do Bem e do Mal e Genealogia da Moral. Completam o mapa o Tao Te King, de Lao-Tsé, a filosofia política de Maquiavel, Rousseau e Thomas More, e os clássicos do espiritismo de Allan Kardec.",
  "São {n} livros de catorze autores, do século VI a.C. a 1908. Comece curto: o Manual de Epicteto se lê em uma sentada e muda a semana; a Apologia de Sócrates mostra um homem defendendo a própria vida com argumentos. Todos com ortografia atualizada, em EPUB, PDF e envio ao Kindle."],
 "comecar": [("manual-de-epicteto", "O estoicismo em poucas páginas: o que depende de você e o que não depende."),
             ("apologia-de-socrates", "Sócrates diante do tribunal de Atenas, defendendo o direito de fazer perguntas."),
             ("meditacoes", "O diário do imperador Marco Aurélio: filosofia escrita pra uso próprio, sem plateia.")],
 "faq": [("Qual livro de filosofia ler primeiro?", "O Manual de Epicteto, se quer prática e curto; a Apologia de Sócrates, se quer conhecer o começo da filosofia ocidental em forma de discurso de defesa."),
         ("Estoicismo tem quais livros aqui?", "Manual de Epicteto, Meditações de Marco Aurélio e Sobre a Brevidade da Vida, de Sêneca. Os três estão nesta prateleira, em edição da casa."),
         ("Nietzsche está completo aqui?", "Estão oito títulos dele, de O Nascimento da Tragédia a Ecce Homo, incluindo Assim Falou Zaratustra e Além do Bem e do Mal.")],
 "vizinhos": ["ensaio-e-ideias", "poesia", "teatro", "novelas"]},
"novelas": {
 "nome": "Novelas",
 "lede": "Entre o conto e o romance, a forma da intensidade: {n} novelas, de A Metamorfose a O Alienista, pra ler em uma ou duas sentadas.",
 "descricao": "{n} novelas clássicas em EPUB e PDF: A Metamorfose, O Alienista, Noites Brancas, Cândido e mais, com ortografia atual.",
 "texto": [
  "A novela é o tamanho exato de uma ideia forte: longa demais pro conto, curta demais pro romance, e por isso mesmo a forma de alguns dos livros mais perfeitos já escritos. A Metamorfose, de Kafka (1915), acorda um homem transformado em inseto e não explica nada; O Alienista, de Machado de Assis, interna a cidade inteira de Itaguaí em nome da ciência; A Morte de Ivan Ilitch, de Tolstói, conta uma vida inteira a partir do leito de morte. Nenhum dos três passaria de cem páginas numa edição comum, e nenhum precisa de mais.",
  "Nesta prateleira de {n} títulos, o século XIX romântico aparece com Amor de Perdição, de Camilo Castelo Branco, e Cinco Minutos, de José de Alencar, os dois destaques da casa. Ao redor, o gótico de Carmilla e O Médico e o Monstro, o fantasma ambíguo de A Outra Volta do Parafuso, de Henry James, a sátira filosófica de Cândido, de Voltaire, o horror de A Sombra sobre Innsmouth, de Lovecraft, e o Natal de Dickens em Um Conto de Natal. Dostoiévski entra duas vezes, com Noites Brancas e Memórias do Subsolo, o romance de ideias em forma de confissão.",
  "É a prateleira ideal pra quem quer clássico sem maratona: quase tudo aqui se lê em uma ou duas sentadas, e a página de cada livro indica o tempo estimado. Comece por O Alienista se quer Machado; por A Metamorfose se quer o estranhamento puro; por Noites Brancas se quer romance curto e luminoso."],
 "comecar": [("o-alienista", "Machado em estado puro: um médico, uma cidade e a ciência virando mania."),
             ("a-metamorfose", "Kafka sem explicação: o inseto mais famoso da literatura, em poucas páginas."),
             ("noites-brancas", "Dostoiévski romântico e breve: quatro noites em São Petersburgo que não se esquecem.")],
 "faq": [("Qual a diferença entre novela, conto e romance?", "O conto resolve uma situação em poucas páginas; a novela desenvolve um arco completo em tamanho médio; o romance sustenta vários arcos e personagens. A Metamorfose e O Alienista são os exemplos clássicos de novela."),
         ("Qual novela ler primeiro?", "O Alienista, de Machado, se quer começar pelo Brasil; A Metamorfose, de Kafka, se quer o clássico mundial mais curto e estranho. Os dois se leem numa sentada."),
         ("Cândido, de Voltaire, é novela ou filosofia?", "É novela filosófica: uma história de aventuras e desastres usada pra discutir otimismo e mal no mundo. Por isso fica aqui, e conversa com a prateleira de filosofia.")],
 "vizinhos": ["contos", "romances-classicos", "terror-e-horror", "filosofia"]},
"ensaio-e-ideias": {
 "nome": "Ensaio e ideias",
 "lede": "A Arte da Guerra, o Manifesto, Os Sertões e a Carta de Caminha: {n} textos que tentaram explicar o mundo, cada um do seu jeito.",
 "descricao": "{n} ensaios e clássicos de ideias em EPUB e PDF: A Arte da Guerra, Manifesto do Partido Comunista, Os Sertões e mais, com ortografia atual.",
 "texto": [
  "Nem todo clássico conta uma história: alguns tentam convencer. Esta prateleira reúne os textos de ideias do acervo, e o arco é largo de propósito. Começa com A Arte da Guerra, de Sun Tzu, escrito na China antiga e citado até hoje em sala de reunião; passa pela Carta de Pero Vaz de Caminha, o primeiro texto escrito no Brasil, em 1500; pelo Sermão da Sexagésima, de Padre Antônio Vieira, a oratória barroca em estado puro; e pelo Kama Sutra, tratado clássico sobre o amor que o Ocidente reduziu a uma caricatura.",
  "O século XIX e o começo do XX trazem o debate moderno: o Manifesto do Partido Comunista, de Marx e Engels (1848), o panfleto mais influente da história; Os Sertões, de Euclides da Cunha, reportagem e ensaio sobre Canudos que inventou uma prosa brasileira; os textos de Nísia Floresta, pioneira do feminismo no Brasil, com Opúsculo Humanitário e Conselhos à Minha Filha; e a sátira de Lima Barreto em Os Bruzundangas. Completam a estante o Bushidô, sobre o código samurai, a Carta ao Pai, de Kafka, e os clássicos de desenvolvimento pessoal de James Allen e Dale Carnegie.",
  "São {n} títulos de quinze autores, do século V a.C. a 1936. Comece por A Arte da Guerra se quer o clássico mais citado; pela Carta de Caminha se quer o documento fundador do Brasil, que se lê em minutos; por Os Sertões se topa o livro mais ambicioso da prateleira. Todos com ortografia atualizada, em EPUB, PDF e Kindle."],
 "comecar": [("a-arte-da-guerra", "Sun Tzu em capítulos curtos: estratégia que atravessou dois milênios e meio."),
             ("carta-de-pero-vaz-de-caminha", "O primeiro texto escrito no Brasil, em 1500: a carta que fundou a literatura daqui."),
             ("os-sertoes", "Euclides da Cunha em Canudos: reportagem, ciência e prosa maior num livro só.")],
 "faq": [("A Arte da Guerra é sobre guerra mesmo?", "É um tratado de estratégia militar da China antiga, escrito em capítulos curtos. Virou referência também fora do campo de batalha, mas o texto original é sobre vencer conflitos com o menor custo possível."),
         ("Os Sertões é romance ou ensaio?", "É ensaio e reportagem: Euclides da Cunha foi a Canudos como jornalista e escreveu um livro que mistura geografia, história e denúncia. Por isso fica nesta prateleira, e não na de romances."),
         ("Tem texto brasileiro antigo aqui?", "Tem: a Carta de Pero Vaz de Caminha (1500), o Sermão da Sexagésima, de Vieira, os ensaios de Nísia Floresta e Os Sertões, de Euclides da Cunha.")],
 "vizinhos": ["filosofia", "romances-classicos", "fabulas", "poesia"]},
}

CSS = """
:root{--fundo:#f6f1e6;--superficie:#fffdf7;--superficie2:#f0e8d7;--texto:#17211a;
--suave:#55624f;--linha:rgba(23,33,26,.16);--verde:#14532d;--verde2:#1f6a3d;
--verde-fundo:#14532d;--verde-fundo-hover:#1f6a3d;--profundo:#0c2d1b;
--suave-verde:#dcead9;--capa-fundo:#e9dfc9;color-scheme:light}
:root[data-tema="escuro"]{--fundo:#0d140f;--superficie:#162019;--superficie2:#1d2a20;
--texto:#f1ebdb;--suave:#b7c2b2;--linha:rgba(241,235,219,.16);--verde:#8fd3a8;
--verde2:#a8dcb8;--verde-fundo:#256b41;--verde-fundo-hover:#1f5c37;
--profundo:#0a2416;--suave-verde:#1d3325;--capa-fundo:#223026;color-scheme:dark}
@media(prefers-color-scheme:dark){:root:not([data-tema="claro"]){
--fundo:#0d140f;--superficie:#162019;--superficie2:#1d2a20;--texto:#f1ebdb;
--suave:#b7c2b2;--linha:rgba(241,235,219,.16);--verde:#8fd3a8;--verde2:#a8dcb8;
--verde-fundo:#256b41;--verde-fundo-hover:#1f5c37;--profundo:#0a2416;
--suave-verde:#1d3325;--capa-fundo:#223026;color-scheme:dark}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
@view-transition{navigation:auto}
body{margin:0;background:var(--fundo);color:var(--texto);overflow-x:clip;
font-family:Archivo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.6;
-webkit-font-smoothing:antialiased;transition:background .25s ease,color .25s ease;
animation:entra .28s ease-out}
@keyframes entra{from{opacity:0}to{opacity:1}}
a{color:var(--verde)}img{max-width:100%}
:focus-visible{outline:3px solid var(--verde);outline-offset:3px;border-radius:6px}
.envoltura{width:min(1180px,100% - 40px);margin-inline:auto}
.topo{border-bottom:1px solid var(--linha);background:var(--fundo)}
.topo-inner{min-height:68px;display:flex;align-items:center;gap:14px 26px;flex-wrap:wrap;padding-block:8px}
.marca{display:inline-flex;align-items:center;gap:10px;text-decoration:none;color:var(--texto)}
.marca img{width:34px;height:34px;border-radius:9px;display:block}
.marca .nome{font-family:Fraunces,Georgia,serif;font-size:26px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca .nome em{font-style:italic;color:var(--verde)}
.topo nav{margin-left:auto;display:flex;flex-wrap:wrap;gap:4px 20px;align-items:center}
.topo nav a{color:var(--suave);text-decoration:none;font-weight:650;font-size:15px;padding:8px 2px}
.topo nav a:hover,.topo nav a[aria-current]{color:var(--verde);text-decoration:underline;text-underline-offset:5px}
.tema-botao{font:inherit;font-weight:650;font-size:14px;color:var(--texto);
background:var(--superficie);border:1.5px solid var(--linha);border-radius:999px;
min-height:40px;padding:7px 16px;cursor:pointer}
.tema-botao:hover{border-color:var(--verde);color:var(--verde)}
.migalha{font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.08em;
text-transform:uppercase;color:var(--suave);margin:26px 0 0;overflow-wrap:anywhere}
.migalha a{color:var(--verde);text-decoration:underline;text-underline-offset:3px}.migalha a:hover{text-decoration:underline}
.sobrelinha{font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:500;
letter-spacing:.18em;text-transform:uppercase;color:var(--verde);margin:0 0 12px}
h1,h2,h3{font-family:Fraunces,Georgia,serif;letter-spacing:-.025em;text-wrap:balance}
h1{font-size:clamp(38px,6vw,64px);line-height:1.02;margin:0 0 14px;font-weight:900}
h1 em,h2 em{font-style:italic;color:var(--verde)}
.lede{font-size:19px;line-height:1.55;color:var(--suave);max-width:62ch;margin:0}
.cabeca{padding-block:34px 8px;max-width:80ch}
.ficha-prateleira{display:flex;flex-wrap:wrap;gap:10px 34px;margin:26px 0 4px;
padding:16px 0;border-top:2px solid var(--texto);border-bottom:1px solid var(--linha)}
.ficha-prateleira div{min-width:0}
.ficha-prateleira dt{font-family:"IBM Plex Mono",monospace;font-size:11px;
letter-spacing:.1em;text-transform:uppercase;color:var(--suave)}
.ficha-prateleira dd{margin:2px 0 0;font-family:Fraunces,Georgia,serif;
font-size:21px;font-weight:800;line-height:1.2}
.acoes{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0 6px}
.botao{display:inline-flex;align-items:center;justify-content:center;min-height:50px;
padding:12px 24px;border-radius:999px;font-weight:750;font-size:15.5px;text-decoration:none;
border:1.5px solid var(--verde-fundo);background:var(--verde-fundo);color:#fffdf7}
.botao:hover{background:var(--verde-fundo-hover)}
.botao.claro{background:transparent;color:var(--texto);border-color:var(--linha)}
.botao.claro:hover{border-color:var(--verde);color:var(--verde)}
.secao{border-top:1px solid var(--linha);padding-block:32px 10px;margin-top:26px}
.secao h2{font-size:clamp(27px,3.6vw,36px);line-height:1.1;margin:0 0 16px;font-weight:800}
.secao h2 .num{font-family:"IBM Plex Mono",monospace;font-size:13px;font-weight:500;
letter-spacing:.14em;color:var(--verde);vertical-align:super;margin-right:10px}
.secao p{margin:0 0 16px;font-size:17px;max-width:74ch}
.comecar-grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}
.comecar-card{display:grid;grid-template-columns:92px minmax(0,1fr);gap:16px;
background:var(--superficie);border:1px solid var(--linha);border-radius:16px;
padding:16px;text-decoration:none;color:var(--texto)}
.comecar-card:hover{border-color:var(--verde)}
.comecar-card img,.rel-card img{display:block;width:100%;height:auto;aspect-ratio:2/3;
object-fit:cover;border-radius:4px 9px 9px 4px;
background:linear-gradient(100deg,var(--capa-fundo) 40%,var(--superficie2) 50%,var(--capa-fundo) 60%);
background-size:220% 100%;animation:brilho 1.6s ease-in-out infinite}
@keyframes brilho{from{background-position:120% 0}to{background-position:-120% 0}}
.comecar-card .ordem{font-family:"IBM Plex Mono",monospace;font-size:11px;
letter-spacing:.12em;text-transform:uppercase;color:var(--verde);display:block;margin-bottom:6px}
.comecar-card strong{font-family:Fraunces,Georgia,serif;font-size:20px;line-height:1.2;display:block}
.comecar-card .autor{color:var(--suave);font-size:14px;display:block;margin:3px 0 8px}
.comecar-card .motivo{font-size:15px;line-height:1.55;display:block}
.relacionados{display:grid;grid-template-columns:repeat(auto-fill,minmax(152px,1fr));gap:16px}
.rel-card{display:block;text-decoration:none;color:var(--texto);background:var(--superficie);
border:1px solid var(--linha);border-radius:14px;padding:14px}
.rel-card:hover{border-color:var(--verde)}
.rel-card img{margin-bottom:12px}
.rel-card strong{display:block;font-family:Fraunces,Georgia,serif;font-size:17.5px;line-height:1.22}
.rel-card span{display:block;color:var(--suave);font-size:14px;margin-top:4px}
.rel-card .etiqueta{display:inline-block;margin-top:9px;font-family:"IBM Plex Mono",monospace;
font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--verde);
border:1px solid var(--linha);border-radius:999px;padding:3px 9px}
.generos-grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.genero-card{display:block;background:var(--superficie);border:1px solid var(--linha);
border-radius:18px;padding:24px;text-decoration:none;color:var(--texto)}
.genero-card:hover{border-color:var(--verde)}
.genero-card .contagem{font-family:"IBM Plex Mono",monospace;font-size:11px;
letter-spacing:.12em;text-transform:uppercase;color:var(--verde)}
.genero-card h2{font-size:29px;margin:8px 0 8px;font-weight:850}
.genero-card p{color:var(--suave);font-size:15.5px;margin:0 0 12px;max-width:none}
.genero-card .exemplos{font-size:14.5px;color:var(--texto)}
.genero-card .ir{color:var(--verde);font-weight:750;font-size:15px}
details{border-bottom:1px solid var(--linha);padding:6px 0;max-width:74ch}
summary{cursor:pointer;font-weight:750;font-size:17px;padding:12px 0}
details p{margin:0 0 16px;color:var(--suave)}
.vizinhos{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.vizinhos a{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;
border:1.5px solid var(--linha);border-radius:999px;text-decoration:none;
font-weight:700;font-size:15px;color:var(--texto);background:var(--superficie)}
.vizinhos a:hover{border-color:var(--verde);color:var(--verde)}
.autores-linha{font-size:16px;color:var(--suave);max-width:80ch}
.autores-linha a{font-weight:650;text-decoration:none}
.autores-linha a:hover{text-decoration:underline}
footer{background:var(--profundo);color:#fffdf7;margin-top:70px}
.rodape{padding-block:38px 30px;display:grid;gap:20px}
.marca-rodape{font-family:Fraunces,Georgia,serif;font-size:30px;font-weight:900;letter-spacing:-.03em}
.marca-rodape em{font-style:italic;color:#a8dcb8}
footer nav{display:flex;flex-wrap:wrap;gap:6px 24px}
footer nav a{color:rgba(255,253,247,.85);text-decoration:none;font-weight:650;padding:6px 0}
footer nav a:hover{color:#fff;text-decoration:underline;text-underline-offset:5px}
.rodape p{color:rgba(255,253,247,.78);margin:0;max-width:70ch}
.rodape p a{color:#fffdf7}
@media(max-width:820px){
  .topo nav{margin-left:0}
  .envoltura{width:min(1180px,100% - 32px)}
  .relacionados{grid-template-columns:repeat(auto-fill,minmax(138px,1fr));gap:12px}
  .generos-grade{grid-template-columns:1fr}
  .comecar-grade{grid-template-columns:1fr}
}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}body{animation:none;transition:none}
  .comecar-card img,.rel-card img{animation:none}
}

/* ===== Padrão único da casa (2026-12-23): header, rodapé e tema
   idênticos aos do início em toda página estática. ===== */
@font-face{font-family:Archivo;font-style:normal;font-weight:400 700;font-display:swap;src:url(/fontes/archivo-latin.woff2) format("woff2")}
@font-face{font-family:Fraunces;font-style:normal;font-weight:500 900;font-display:swap;src:url(/fontes/fraunces-latin.woff2) format("woff2")}
@font-face{font-family:Fraunces;font-style:italic;font-weight:500 700;font-display:swap;src:url(/fontes/fraunces-italico-latin.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-style:normal;font-weight:400 500;font-display:swap;src:url(/fontes/ibm-plex-mono-400-latin.woff2) format("woff2")}
:root{--fundo:#f6f1e6;--fundo-2:#eee6d4;--superficie:#fffdf7;--superficie2:#f0e8d7;--superficie-2:#f0e8d7;
--texto:#17211a;--suave:#5d685e;--texto-suave:#5d685e;--linha:rgba(23,33,26,.14);--linha-forte:rgba(23,33,26,.28);
--verde:#14532d;--verde2:#1f6a3d;--verde-2:#1f6a3d;--verde-fundo:#14532d;--verde-fundo-hover:#1f6a3d;
--profundo:#0c2d1b;--verde-profundo:#0c2d1b;--suave-verde:#dcead9;--verde-suave:#dcead9;--capa-fundo:#e9dfc9;
--ouro-botao:#6b4707;--ouro-fundo:#8a5c0d;--ouro-texto:#ffffff;color-scheme:light}
:root[data-tema="escuro"]{--fundo:#0d140f;--fundo-2:#121c15;--superficie:#162019;--superficie2:#1d2a20;--superficie-2:#1d2a20;
--texto:#f1ebdb;--suave:#aeb9aa;--texto-suave:#aeb9aa;--linha:rgba(241,235,219,.15);--linha-forte:rgba(241,235,219,.32);
--verde:#7fc79a;--verde2:#2e8a52;--verde-2:#2e8a52;--verde-fundo:#256b41;--verde-fundo-hover:#1f5c37;
--profundo:#0a2416;--verde-profundo:#0a2416;--suave-verde:#1d3325;--verde-suave:#1d3325;--capa-fundo:#223026;
--ouro-botao:#e8b95c;--ouro-fundo:#d9a441;--ouro-texto:#2a1e05;color-scheme:dark}
@media(prefers-color-scheme:dark){:root:not([data-tema="claro"]){--fundo:#0d140f;--fundo-2:#121c15;--superficie:#162019;--superficie2:#1d2a20;--superficie-2:#1d2a20;
--texto:#f1ebdb;--suave:#aeb9aa;--texto-suave:#aeb9aa;--linha:rgba(241,235,219,.15);--linha-forte:rgba(241,235,219,.32);
--verde:#7fc79a;--verde2:#2e8a52;--verde-2:#2e8a52;--verde-fundo:#256b41;--verde-fundo-hover:#1f5c37;
--profundo:#0a2416;--verde-profundo:#0a2416;--suave-verde:#1d3325;--verde-suave:#1d3325;--capa-fundo:#223026;
--ouro-botao:#e8b95c;--ouro-fundo:#d9a441;--ouro-texto:#2a1e05;color-scheme:dark}}
body{background:var(--fundo);color:var(--texto);transition:background .25s ease,color .25s ease}
*{box-sizing:border-box}
.envoltura{width:min(1280px,100% - 40px);margin-inline:auto}
.tema p,details p{color:var(--texto-suave)}
.capa img,.rel-card img{background:var(--capa-fundo)}
.botao{background:var(--verde-fundo);border-color:var(--verde-fundo);color:#fff}
.botao:hover{background:var(--verde-fundo-hover)}
.botao.claro{background:transparent;color:var(--texto);border-color:var(--linha-forte)}
.botao.claro:hover{border-color:var(--verde);color:var(--verde)}
.cartao-contato{background:var(--verde-profundo)}
.pagina-texto{padding-bottom:0}
/* header igual ao do início */
.topo{position:sticky;top:0;z-index:60;border-bottom:1px solid var(--linha);
background:color-mix(in srgb,var(--fundo) 97%,transparent);
backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);transition:box-shadow .25s ease}
.topo.rolado{box-shadow:0 18px 36px -28px rgba(10,30,18,.5)}
.topo-inner{min-height:78px;display:flex;align-items:center;gap:clamp(16px,2vw,28px);flex-wrap:nowrap;padding-block:0}
.marca{display:inline-flex;align-items:center;gap:12px;text-decoration:none;flex:none;border-radius:14px;color:var(--texto)}
.marca img{width:40px;height:40px;border-radius:11px;display:block;border:1px solid var(--linha)}
.marca-texto{display:grid;align-items:center}
.marca .nome{font-family:Fraunces,Georgia,serif;font-size:28px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca .nome em{font-style:italic;font-weight:700;color:var(--verde)}
.topo nav{margin-left:auto;display:flex;align-items:center;gap:10px;flex-wrap:nowrap}
.nav-grupo{display:flex;align-items:center;gap:2px}
.nav-grupo+.nav-grupo{padding-left:11px;border-left:1px solid var(--linha)}
.nav-rotulo{display:none}
.nav-grupo>a{display:inline-flex;align-items:center;text-decoration:none;white-space:nowrap;font-weight:650;
font-size:14.5px;line-height:1;color:var(--texto-suave);padding:10px 8px;border-radius:999px;
transition:color .16s ease,background .16s ease,transform .16s ease}
.nav-grupo>a:hover{color:var(--texto);background:var(--superficie-2);transform:translateY(-1px)}
.nav-grupo>a[aria-current="page"]{background:var(--verde-fundo);color:#fff}
.topo-acoes{display:flex;align-items:center;gap:7px;margin-left:2px;padding-left:11px;border-left:1px solid var(--linha)}
.topo .botao-conta{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:10px 13px;
border-radius:999px;white-space:nowrap;text-decoration:none;border:1.5px solid var(--linha-forte);
background:var(--superficie);color:var(--texto);font-weight:750;font-size:14.5px;line-height:1;
transition:border-color .16s ease,color .16s ease,background .16s ease,transform .16s ease}
.topo .botao-conta:hover{border-color:var(--verde);color:var(--verde);transform:translateY(-1px)}
.topo .botao-conta.logado,.topo .botao-criar{background:var(--verde-fundo);border-color:var(--verde-fundo);color:#fff}
.topo .botao-conta.logado:hover,.topo .botao-criar:hover{background:var(--verde-fundo-hover);border-color:var(--verde-fundo-hover);color:#fff}
.topo .botao-apoiar{gap:7px;border-color:color-mix(in srgb,var(--ouro-botao) 62%,transparent);
background:color-mix(in srgb,var(--ouro-botao) 10%,var(--superficie));color:var(--ouro-botao)}
.topo .botao-apoiar svg{width:16px;height:16px;flex:none}
.topo .botao-apoiar:hover{border-color:var(--ouro-botao);color:var(--ouro-botao);
background:color-mix(in srgb,var(--ouro-botao) 18%,var(--superficie))}
.controle-tema{display:inline-flex;gap:2px;padding:3px;border:1px solid var(--linha);border-radius:999px;background:var(--superficie);flex:none}
.controle-tema button{width:34px;height:34px;display:grid;place-items:center;border:0;border-radius:999px;
background:transparent;color:var(--texto-suave);cursor:pointer;transition:background .16s ease,color .16s ease}
.controle-tema button:hover{color:var(--texto);background:var(--superficie-2)}
.controle-tema button[aria-pressed="true"]{background:var(--verde-fundo);color:#fff}
.controle-tema svg{width:16px;height:16px}
.botao-menu{display:none}
@media(max-width:1180px){.topo nav{gap:12px}.nav-grupo+.nav-grupo{padding-left:12px}
.nav-grupo>a{padding:10px 9px;font-size:14px}.topo-acoes{gap:8px;padding-left:12px}
.topo .botao-conta{padding:10px 14px}.controle-tema button{width:34px;height:34px}}
@media(max-width:1024px){
.topo-inner{min-height:66px;gap:14px}
.marca img{width:36px;height:36px}.marca .nome{font-size:25px}
.botao-menu{margin-left:auto;display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:10px 16px;
border:1.5px solid var(--linha-forte);border-radius:999px;background:var(--superficie);color:var(--texto);
font-weight:750;font-size:14.5px;font-family:inherit;cursor:pointer}
.botao-menu .hamb{display:grid;gap:4px;width:18px}
.botao-menu .hamb i{display:block;height:2px;border-radius:2px;background:currentColor;transition:transform .2s ease,opacity .2s ease}
.topo.menu-aberto .hamb i:nth-child(1){transform:translateY(6px) rotate(45deg)}
.topo.menu-aberto .hamb i:nth-child(2){opacity:0}
.topo.menu-aberto .hamb i:nth-child(3){transform:translateY(-6px) rotate(-45deg)}
.topo nav{position:absolute;left:0;right:0;top:100%;display:none;flex-direction:column;align-items:stretch;
gap:2px;margin:0;padding:8px 18px 20px;max-height:calc(100dvh - 66px);overflow-y:auto;
background:var(--fundo);border-bottom:1px solid var(--linha);box-shadow:0 34px 48px -30px rgba(10,30,18,.55)}
.topo.menu-aberto nav{display:flex}
.nav-grupo{flex-direction:column;align-items:stretch;gap:2px;padding:10px 0 6px}
.nav-grupo+.nav-grupo{padding-left:0;border-left:0;border-top:1px solid var(--linha)}
.nav-rotulo{display:block;padding:2px 12px 8px;font-family:"IBM Plex Mono",monospace;font-size:10.5px;
font-weight:500;letter-spacing:.18em;text-transform:uppercase;color:var(--verde)}
.nav-grupo>a{min-height:50px;padding:12px;border-radius:14px;font-family:Fraunces,Georgia,serif;
font-size:21px;font-weight:700;color:var(--texto)}
.nav-grupo>a:hover{transform:none;background:var(--superficie-2)}
.nav-grupo>a[aria-current="page"]{background:var(--verde-suave);color:var(--verde)}
.topo-acoes{flex-wrap:wrap;gap:10px;margin:10px 0 0;padding:16px 0 2px;border-left:0;border-top:1px solid var(--linha)}
.topo .botao-conta{flex:1 1 140px;min-height:50px;font-size:15.5px}
.controle-tema{margin-left:auto}.controle-tema button{width:42px;height:42px}}
/* rodapé igual ao do início */
footer{background:var(--verde-profundo);color:#fffdf7;margin-top:64px}
.linha-rodape{display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:36px 32px;
align-items:start;padding-block:48px 40px}
.rodape-org-marca{grid-column:span 2;min-width:0;padding-right:12px}
.marca-rodape{font-family:Fraunces,Georgia,serif;font-size:32px;font-weight:900;letter-spacing:-.03em;line-height:1}
.marca-rodape em{font-style:italic;color:#a8dcb8}
.rodape-org-frase{margin:14px 0 0;max-width:34ch;color:rgba(255,253,247,.72);line-height:1.6;font-size:15px}
.rodape-org-formatos{margin:18px 0 0;font-family:"IBM Plex Mono",monospace;font-size:11px;
letter-spacing:.14em;text-transform:uppercase;color:#a8dcb8}
.rodape-org-grupo{min-width:0}
.rodape-org-grupo h2{margin:4px 0 14px;font-family:"IBM Plex Mono",monospace;font-size:11.5px;font-weight:600;
letter-spacing:.16em;text-transform:uppercase;color:#a8dcb8;padding-bottom:10px;
border-bottom:1px solid rgba(168,220,184,.28)}
.rodape-org-grupo h2 .rodape-org-num{color:rgba(255,253,247,.68);margin-right:8px}
.rodape-org-grupo ul{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.rodape-org-grupo a{display:inline-flex;align-items:center;min-height:40px;padding:4px 0;
color:rgba(255,253,247,.8);text-decoration:none;font-weight:600;font-size:15px;transition:color .16s ease}
.rodape-org-grupo a:hover{color:#fff;text-decoration:underline;text-underline-offset:5px}
.rodape-org-grupo a:focus-visible{outline:2px solid #a8dcb8;outline-offset:3px;border-radius:4px}
.rodape-org-grupo a[hidden]{display:none}
.rodape-credito{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;padding-block:20px;
border-top:1px solid rgba(255,255,255,.15);color:rgba(255,253,247,.58);font-size:13px}
@media(max-width:820px){.envoltura{width:min(1280px,100% - 32px)}
.linha-rodape{gap:28px 20px;padding-block:40px 32px}
.rodape-org-marca{grid-column:1/-1}}
@media(prefers-reduced-motion:reduce){.topo,.topo nav a,.topo .botao-conta{transition:none}}

/* ===== Navegacao enxuta (2026-12-24): header com o essencial,
   Minha leitura num painel rotulado, rodape em tres grupos. ===== */
.topo-inner{min-height:70px}
.nav-leitura{position:relative}
.nav-abrir{display:inline-flex;align-items:center;gap:5px;border:0;background:transparent;cursor:pointer;
  font:inherit;font-weight:650;font-size:14.5px;line-height:1;color:var(--texto-suave);
  padding:10px 8px;border-radius:999px;white-space:nowrap;
  transition:color .16s ease,background .16s ease}
.nav-abrir svg{width:14px;height:14px;flex:none;transition:transform .18s ease}
.nav-abrir:hover{color:var(--texto);background:var(--superficie-2)}
.nav-leitura.aberto .nav-abrir{color:var(--texto);background:var(--superficie-2)}
.nav-leitura.aberto .nav-abrir svg{transform:rotate(180deg)}
.nav-leitura:has(.nav-painel a[aria-current="page"]) .nav-abrir{background:var(--verde-fundo);color:#fff}
.nav-painel{position:absolute;top:calc(100% + 14px);right:0;width:308px;max-width:calc(100vw - 32px);
  display:grid;gap:2px;padding:8px;background:var(--superficie);border:1px solid var(--linha);
  border-radius:18px;box-shadow:0 34px 54px -28px rgba(10,30,18,.5);z-index:70;
  opacity:0;visibility:hidden;transform:translateY(-5px);
  transition:opacity .18s ease,transform .18s ease,visibility .18s}
.nav-leitura.aberto .nav-painel{opacity:1;visibility:visible;transform:none}
.nav-painel a{display:grid;gap:2px;padding:10px 12px;border-radius:12px;text-decoration:none;
  transition:background .14s ease}
.nav-painel a:hover{background:var(--superficie-2)}
.nav-item-nome{font-weight:700;font-size:15px;color:var(--texto);line-height:1.25}
.nav-item-desc{font-size:13px;color:var(--texto-suave);line-height:1.4}
.nav-painel a[aria-current="page"]{background:var(--verde-suave)}
.nav-painel a[aria-current="page"] .nav-item-nome{color:var(--verde)}
.linha-rodape{grid-template-columns:minmax(240px,1.5fr) 1fr 1fr 1fr;gap:36px 40px}
.rodape-org-marca{grid-column:auto}
.rodape-org-grupo h2{border-bottom:0;padding-bottom:0;margin-bottom:10px}
.rodape-org-grupo li:has(>a[hidden]){display:none}
@media(max-width:1024px){
  .topo-inner{min-height:64px}
  .nav-abrir{display:none}
  .nav-painel{position:static;width:auto;max-width:none;padding:0;background:transparent;border:0;
    border-radius:0;box-shadow:none;opacity:1;visibility:visible;transform:none;gap:2px}
  .nav-painel a{min-height:50px;padding:9px 12px;border-radius:14px;gap:1px}
  .nav-item-nome{font-family:Fraunces,Georgia,serif;font-size:21px;font-weight:700}
  .nav-item-desc{font-size:13.5px}
  .nav-painel a:hover{background:var(--superficie-2)}
  .linha-rodape{grid-template-columns:1fr 1fr;gap:30px 24px;padding-block:38px 30px}
  .rodape-org-marca{grid-column:1/-1}
  .linha-rodape>.rodape-org-grupo:last-child{grid-column:1/-1}
  .linha-rodape>.rodape-org-grupo:last-child ul{grid-template-columns:1fr 1fr;column-gap:24px}
}
@media(max-width:430px){
  .linha-rodape{gap:26px 18px}
  .rodape-org-grupo a{font-size:14.5px}
}
@media(prefers-reduced-motion:reduce){
  .nav-painel,.nav-abrir,.nav-abrir svg{transition:none}
}
""".strip()

SCRIPT_TEMA = """<script>
(function(){try{var t=localStorage.getItem("unlibrary-tema");
if(t==="claro"||t==="escuro")document.documentElement.dataset.tema=t;}catch(e){}})();
</script>"""

SCRIPT_BOTAO = """<script>
(function(){var b=document.getElementById("botao-tema");if(!b)return;
function atual(){var t=document.documentElement.dataset.tema;
if(t)return t;return matchMedia("(prefers-color-scheme: dark)").matches?"escuro":"claro";}
function rotulo(){b.textContent=atual()==="escuro"?"Tema claro":"Tema escuro";
b.setAttribute("aria-label","Mudar para o tema "+(atual()==="escuro"?"claro":"escuro"));}
b.addEventListener("click",function(){var novo=atual()==="escuro"?"claro":"escuro";
document.documentElement.dataset.tema=novo;
try{localStorage.setItem("unlibrary-tema",novo);}catch(e){}rotulo();});
rotulo();})();
</script>"""


def esc(v):
    return html.escape(str(v if v is not None else ""), quote=True)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s))
                   if unicodedata.category(c) != "Mn").lower()


def slug_autor(nome):
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", sem_acento(nome)))


def ano_texto(ano):
    try:
        a = int(ano)
    except (TypeError, ValueError):
        return str(ano or "")
    return f"{abs(a)} a.C." if a < 0 else str(a)


def capa_de(livro):
    return livro.get("capa_externa_url") or livro.get("capa_url") or \
        f"/edicoes/{livro['slug']}-capa.jpg"


def cabeca(titulo, descricao, url, jsonld):
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<script src="/assets/conta-cabeca.js?v=1"></script>
<script>try{{var t=localStorage.getItem("unlibrary-tema");if(t==="claro"||t==="escuro")document.documentElement.dataset.tema=t}}catch(e){{}}</script>
<meta name="google-site-verification" content="{META_VERIFICACAO}">
<meta name="google-adsense-account" content="{META_ADSENSE}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<link rel="icon" href="/favicon-v2.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32-v2.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon-v2.png">
<meta name="theme-color" content="#123524">
<meta property="og:type" content="website">
<meta property="og:site_name" content="UnLibrary">
<meta name="application-name" content="UnLibrary">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-title" content="UnLibrary">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/compartilhar.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(titulo)}">
<meta name="twitter:description" content="{esc(descricao)}">
<meta name="twitter:image" content="{BASE}/compartilhar.jpg">
{SCRIPT_TEMA}
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
<style>
{CSS}
</style>
</head>
<body>"""


def topo(atual="generos"):
    marca_generos = ' aria-current="page"' if atual == "generos" else ""
    return f"""
<header class="topo">
  <div class="envoltura topo-inner">
    <a class="marca" href="/" aria-label="UnLibrary, página inicial">
      <img src="/icon-96-v2.png" srcset="/icon-96-v2.png 96w, /icon-192-v2.png 192w" sizes="40px" alt="" width="40" height="40">
      <span class="marca-texto">
        <span class="nome"><em>Un</em>Library</span>
      </span>
    </a>
    <button type="button" class="botao-menu" id="botao-menu" aria-expanded="false" aria-controls="menu-principal" aria-label="Abrir menu">
      <span class="hamb" aria-hidden="true"><i></i><i></i><i></i></span>Menu
    </button>
    <nav aria-label="Navegação principal" id="menu-principal">
      <div class="nav-grupo">
        <span class="nav-rotulo" aria-hidden="true">Explorar</span>
        <a href="/acervo" data-rota="acervo">Acervo</a>
        <a href="/colecoes" data-rota="colecoes">Coleções</a>
        <a href="/estante" data-rota="estante">Estante</a>
      </div>
      <div class="nav-grupo nav-leitura">
        <span class="nav-rotulo" aria-hidden="true">Minha leitura</span>
        <button type="button" class="nav-abrir" id="nav-abrir-leitura" aria-expanded="false" aria-haspopup="true" aria-controls="nav-painel-leitura">Minha leitura <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>
        <div class="nav-painel" id="nav-painel-leitura">
          <a href="/trilhas" data-rota="trilhas"><span class="nav-item-nome">Trilhas</span><span class="nav-item-desc">Caminhos de leitura com ordem e progresso</span></a>
          <a href="/listas" data-rota="listas"><span class="nav-item-nome">Listas</span><span class="nav-item-desc">Coleções montadas por você</span></a>
          <a href="/grupos" data-rota="grupos"><span class="nav-item-nome">Grupos</span><span class="nav-item-desc">Leitura com outras pessoas</span></a>
          <a href="/pedidos" data-rota="pedidos"><span class="nav-item-nome">Pedidos</span><span class="nav-item-desc">Peça um livro pro acervo</span></a>
        </div>
      </div>
      <div class="topo-acoes">
        <a href="/apoiar" data-rota="apoiar" class="botao-conta botao-apoiar" aria-label="Apoiar a UnLibrary"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19.5 12.6 12 20l-7.5-7.4A5 5 0 1 1 12 6.2a5 5 0 1 1 7.5 6.4z"/></svg>Apoiar</a>
        <a href="/entrar" data-rota="conta" class="botao-conta" id="link-conta">Entrar</a>
        <a href="/criar-conta" data-rota="conta" class="botao-conta botao-criar" id="link-criar">Criar conta</a>
        <div class="controle-tema" role="group" aria-label="Tema do site">
          <button type="button" data-tema-modo="claro" aria-pressed="false" aria-label="Tema claro" title="Claro">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
          </button>
          <button type="button" data-tema-modo="automatico" aria-pressed="true" aria-label="Tema automático, segue o aparelho" title="Automático">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none"/></svg>
          </button>
          <button type="button" data-tema-modo="escuro" aria-pressed="false" aria-label="Tema escuro" title="Escuro">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/></svg>
          </button>
        </div>
      </div>
    </nav>
  </div>
</header>"""


def rodape(total):
    return f"""
<footer>
  <div class="envoltura linha-rodape">
    <div class="rodape-org-marca">
      <span class="marca-rodape"><em>Un</em>Library</span>
      <p class="rodape-org-frase">Clássicos na grafia de hoje, para ler onde você estiver.</p>
      <p class="rodape-org-formatos">416 livros · 152 autores</p>
    </div>
    <nav class="rodape-org-grupo" aria-label="Explorar">
      <h2>Explorar</h2>
      <ul>
        <li><a href="/acervo">Acervo</a></li>
        <li><a href="/colecoes">Coleções</a></li>
        <li><a href="/trilhas">Trilhas de leitura</a></li>
        <li><a href="/generos">Gêneros</a></li>
        <li><a href="/comece-aqui">Comece aqui</a></li>
        <li><a href="/paises">Países</a></li>
      </ul>
    </nav>
    <nav class="rodape-org-grupo" aria-label="Sua leitura">
      <h2>Sua leitura</h2>
      <ul>
        <li><a href="/estante">Estante</a></li>
        <li><a href="/listas">Listas</a></li>
        <li><a href="/grupos">Grupos de leitura</a></li>
        <li><a href="/pedidos">Pedir um livro</a></li>
        <li><a href="/entrar" data-rodape-deslogado>Entrar</a></li>
        <li><a href="/criar-conta" data-rodape-deslogado>Criar conta</a></li>
        <li><a href="/conta" data-rodape-logado hidden>Minha conta</a></li>
      </ul>
    </nav>
    <nav class="rodape-org-grupo" aria-label="A UnLibrary">
      <h2>A UnLibrary</h2>
      <ul>
        <li><a href="/sobre">Sobre</a></li>
        <li><a href="/apoiar">Apoiar a UnLibrary</a></li>
        <li><a href="/privacidade">Privacidade</a></li>
        <li><a href="/termos">Termos e Condições</a></li>
      </ul>
    </nav>
  </div>
  <div class="envoltura rodape-credito">
    <span>UnLibrary — edições da casa, livro por livro.</span>
  </div>
</footer>
{SCRIPT_BOTAO}
<script src="/assets/pagina-estatica.js" defer></script>
</body>
</html>
"""


def card(livro):
    return (f'<a class="rel-card" href="/livro/{esc(livro["slug"])}.html">'
            f'<img src="{esc(capa_de(livro))}" alt="Capa de {esc(livro["titulo"])}" '
            f'width="400" height="600" loading="lazy" decoding="async" '
            f'onerror="this.onerror=null;this.src=\'/edicoes/{esc(livro["slug"])}-capa.jpg\'">'
            f'<strong>{esc(livro["titulo"])}</strong>'
            f'<span>{esc(livro["autor"])} · {esc(ano_texto(livro.get("ano")))}</span>'
            f'<span class="etiqueta">{esc(livro.get("genero", ""))}</span></a>')


def pagina_genero(slug, livros, catalogo_por_slug, total):
    ed = EDITORIAL[slug]
    n = len(livros)
    nome = ed["nome"]
    url = f"{BASE}/genero/{slug}"
    titulo = f"{nome}: {n} clássicos pra baixar e ler | UnLibrary"
    descricao = ed["descricao"].format(n=n)
    autores = sorted({x["autor"] for x in livros},
                     key=lambda a: -sum(1 for x in livros if x["autor"] == a))
    anos = [x["ano"] for x in livros if isinstance(x.get("ano"), int)]
    mais_antigo = min(livros, key=lambda x: x["ano"] if isinstance(x.get("ano"), int) else 9999)
    ordenados = sorted(livros, key=lambda x: (not x.get("destaque"), x.get("ordem", 9999)))
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": nome, "url": url,
         "description": descricao, "inLanguage": "pt-BR",
         "isPartOf": {"@type": "WebSite", "name": "UnLibrary", "url": BASE + "/"}},
        {"@type": "ItemList", "name": f"Livros de {nome.lower()} na UnLibrary",
         "numberOfItems": n,
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1,
              "url": f"{BASE}/livro/{x['slug']}", "name": x["titulo"]}
             for i, x in enumerate(ordenados)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Gêneros", "item": BASE + "/generos"},
            {"@type": "ListItem", "position": 3, "name": nome, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q.format(n=n),
             "acceptedAnswer": {"@type": "Answer", "text": r.format(n=n)}}
            for q, r in ed["faq"]]},
    ]}
    comecar = []
    for i, (slug_livro, motivo) in enumerate(ed["comecar"], 1):
        x = catalogo_por_slug[slug_livro]
        assert x in livros, f"{slug_livro} não está em {slug}"
        comecar.append(
            f'<a class="comecar-card" href="/livro/{esc(x["slug"])}">'
            f'<img src="{esc(capa_de(x))}" alt="Capa de {esc(x["titulo"])}" '
            f'width="400" height="600" loading="lazy" decoding="async" '
            f'onerror="this.onerror=null;this.src=\'/edicoes/{esc(x["slug"])}-capa.jpg\'">'
            f'<span><span class="ordem">Comece por aqui · {i}</span>'
            f'<strong>{esc(x["titulo"])}</strong>'
            f'<span class="autor">{esc(x["autor"])} · {esc(ano_texto(x.get("ano")))}</span>'
            f'<span class="motivo">{esc(motivo)}</span></span></a>')
    autores_html = " · ".join(
        f'<a href="/autor/{slug_autor(a)}.html">{esc(a)}</a>' for a in autores[:18])
    if len(autores) > 18:
        autores_html += f' · e mais {len(autores) - 18} autores na lista completa acima'
    vizinhos = "".join(
        f'<a href="/genero/{v}.html">{esc(EDITORIAL[v]["nome"])}</a>'
        for v in ed["vizinhos"])
    faq = "".join(
        f"<details><summary>{esc(q.format(n=n))}</summary><p>{esc(r.format(n=n))}</p></details>"
        for q, r in ed["faq"])
    texto = "\n".join(f"<p>{esc(p.format(n=n))}</p>" for p in ed["texto"])
    cards = "\n".join(card(x) for x in ordenados)
    return f"""{cabeca(titulo, descricao, url, jsonld)}
{topo()}
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui">
    <a href="/">Início</a> / <a href="/generos">Gêneros</a> / {esc(nome)}
  </nav>
  <div class="cabeca">
    <p class="sobrelinha">Gênero · {n} livros na casa</p>
    <h1>{esc(nome)}</h1>
    <p class="lede">{esc(ed["lede"].format(n=n))}</p>
    <dl class="ficha-prateleira">
      <div><dt>Livros</dt><dd>{n}</dd></div>
      <div><dt>Autores</dt><dd>{len(autores)}</dd></div>
      <div><dt>Mais antigo</dt><dd>{esc(mais_antigo["titulo"])} ({esc(ano_texto(mais_antigo.get("ano")))})</dd></div>
      <div><dt>Formatos</dt><dd>EPUB · PDF · Kindle</dd></div>
    </dl>
    <div class="acoes">
      <a class="botao" href="/acervo">Filtrar no acervo</a>
      <a class="botao claro" href="/generos">Todos os gêneros</a>
    </div>
  </div>
  <section class="secao"><h2><span class="num">01</span>A prateleira, <em>explicada</em></h2>
{texto}
  </section>
  <section class="secao"><h2><span class="num">02</span>Por onde <em>começar</em></h2>
    <div class="comecar-grade">
{chr(10).join(comecar)}
    </div>
  </section>
  <section class="secao"><h2><span class="num">03</span>Todos os {n} livros</h2>
    <p>Na ordem da casa: primeiro os destaques, depois o restante do acervo. Cada capa abre a página completa do livro, com sinopse, temas, personagens e os botões de baixar em EPUB e PDF ou enviar ao Kindle.</p>
    <div class="relacionados">
{cards}
    </div>
  </section>
  <section class="secao"><h2><span class="num">04</span>Quem escreve aqui</h2>
    <p class="autores-linha">{autores_html}</p>
  </section>
  <section class="secao"><h2><span class="num">05</span>Perguntas de quem chega</h2>
{faq}
  </section>
  <section class="secao"><h2><span class="num">06</span>Continue por outra prateleira</h2>
    <div class="vizinhos">{vizinhos}</div>
    <p>Ou volte pra <a href="/generos">lista de gêneros</a>, passe pelas <a href="/colecoes">coleções montadas à mão</a> e pelos <a href="/paises">livros por país</a>, ou filtre o <a href="/acervo">acervo inteiro</a> do seu jeito.</p>
  </section>
</main>
{rodape(total)}"""


def pagina_indice(grupos, total):
    url = BASE + "/generos"
    titulo = "Gêneros: as prateleiras da casa | UnLibrary"
    descricao = (f"Os {total} clássicos da UnLibrary organizados por gênero: romances, "
                 "contos, poesia, terror, fábulas, teatro, filosofia e mais, pra baixar "
                 "em EPUB e PDF ou enviar ao Kindle.")
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Gêneros da UnLibrary", "url": url,
         "description": descricao, "inLanguage": "pt-BR"},
        {"@type": "ItemList", "name": "Gêneros", "numberOfItems": len(grupos),
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1,
              "url": f"{BASE}/genero/{slug}", "name": EDITORIAL[slug]["nome"]}
             for i, slug in enumerate(grupos)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "UnLibrary", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Gêneros", "item": url}]},
    ]}
    cards = []
    for slug, livros in grupos.items():
        ed = EDITORIAL[slug]
        ordenados = sorted(livros, key=lambda x: (not x.get("destaque"), x.get("ordem", 9999)))
        exemplos = ", ".join(x["titulo"] for x in ordenados[:3])
        cards.append(
            f'<a class="genero-card" href="/genero/{slug}.html">'
            f'<span class="contagem">{len(livros)} livros</span>'
            f'<h2>{esc(ed["nome"])}</h2>'
            f'<p>{esc(ed["lede"].format(n=len(livros)))}</p>'
            f'<p class="exemplos">Na prateleira: {esc(exemplos)}.</p>'
            f'<span class="ir">Ver a prateleira ›</span></a>')
    return f"""{cabeca(titulo, descricao, url, jsonld)}
{topo()}
<main class="envoltura">
  <nav class="migalha" aria-label="Você está aqui"><a href="/">Início</a> / Gêneros</nav>
  <div class="cabeca">
    <p class="sobrelinha">Gêneros · {len(grupos)} prateleiras · {total} livros</p>
    <h1>Escolha pela <em>prateleira</em>.</h1>
    <p class="lede">Cada gênero da casa tem página própria, com o caminho de leitura explicado e todos os livros da prateleira. É o jeito de entrar nos {total} clássicos pelo tipo de história que você quer ler hoje, sem depender da busca.</p>
    <div class="acoes">
      <a class="botao" href="/acervo">Filtrar no acervo</a>
      <a class="botao claro" href="/colecoes">Coleções da casa</a>
    </div>
  </div>
  <section class="secao"><h2><span class="num">01</span>As prateleiras</h2>
    <div class="generos-grade">
{chr(10).join(cards)}
    </div>
  </section>
  <section class="secao"><h2><span class="num">02</span>Como a casa organiza</h2>
    <p>Cada livro do acervo entra em uma prateleira só, pelo gênero principal da obra: Frankenstein fica em terror e horror, pelo romance gótico, e O Alienista fica em novelas, pelo tamanho. Dentro de cada página, os destaques da casa vêm primeiro e o restante segue a ordem do acervo.</p>
    <p>Prefere outro recorte? As <a href="/colecoes">coleções</a> juntam livros por tema e por autor, a página de <a href="/paises">países</a> organiza pela origem, e os filtros do <a href="/acervo">acervo</a> combinam gênero, subgênero, autor e época do seu jeito.</p>
  </section>
</main>
{rodape(total)}"""


def atualizar_sitemap(site, urls, data):
    caminho = site / "sitemap.xml"
    texto = caminho.read_text(encoding="utf-8")
    novas = [u for u in urls if f"<loc>{u}</loc>" not in texto]
    if not novas:
        return 0
    bloco = "".join(
        f"<url><loc>{u}</loc><lastmod>{data}</lastmod></url>\n" for u in novas)
    assert "</urlset>" in texto
    caminho.write_text(texto.replace("</urlset>", bloco + "</urlset>"),
                       encoding="utf-8")
    return len(novas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--data", default="2026-12-23")
    args = ap.parse_args()
    site = Path(args.raiz) / "site"
    catalogo = json.loads((site / "catalogo.json").read_text(encoding="utf-8"))
    por_slug = {x["slug"]: x for x in catalogo}
    grupos = {}
    vistos = []
    for slug, generos in TAXONOMIA.items():
        livros = [x for x in catalogo if x.get("genero") in generos]
        assert livros, slug
        grupos[slug] = livros
        vistos += [x["slug"] for x in livros]
    fora = [x["slug"] for x in catalogo if x["slug"] not in set(vistos)]
    assert not fora, f"livros fora da taxonomia: {fora}"
    assert len(vistos) == len(set(vistos)) == len(catalogo), "livro em duas prateleiras"
    destino = site / "genero"
    destino.mkdir(exist_ok=True)
    for slug, livros in grupos.items():
        (destino / f"{slug}.html").write_text(
            pagina_genero(slug, livros, por_slug, len(catalogo)), encoding="utf-8")
        print(slug, len(livros))
    (site / "generos.html").write_text(
        pagina_indice(grupos, len(catalogo)), encoding="utf-8")
    urls = [BASE + "/generos"] + \
        [f"{BASE}/genero/{slug}" for slug in grupos]
    print("sitemap +", atualizar_sitemap(site, urls, args.data), "urls")
    print("total", len(catalogo), "gêneros", len(grupos))


if __name__ == "__main__":
    main()
