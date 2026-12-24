#!/usr/bin/env python3
"""UnLibrary — edições modernizadas pt-BR 2026 dos clássicos da prateleira.
Baixa já feito em ../edicoes-fontes/<id>.txt (Project Gutenberg).
Modernização: ortografia atual + vocabulário arcaico atualizado,
sem reescrever a obra. Gera EPUB + PDF com capa em alta qualidade."""
import re, os, json, zipfile, html, textwrap, unicodedata
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(BASE, "..", "edicoes-fontes")
SAIDA = os.path.join(BASE, "..", "site", "edicoes")
os.makedirs(SAIDA, exist_ok=True)

LIVROS = [
    # id, slug, titulo, autor, ano, verso, cor fundo, cor destaque, motivo
    ("55752","dom-casmurro","Dom Casmurro","Machado de Assis",1899,False,(24,32,38),(196,154,74),"olhos"),
    ("54829","memorias-postumas-de-bras-cubas","Memórias póstumas de Brás Cubas","Machado de Assis",1881,False,(38,30,24),(206,120,72),"espiral"),
    ("55682","quincas-borba","Quincas Borba","Machado de Assis",1891,False,(30,40,30),(150,180,90),"circulos"),
    ("40409","os-maias","Os Maias","Eça de Queiroz",1888,False,(28,26,44),(170,140,210),"arcos"),
    ("3333","os-lusiadas","Os Lusíadas","Luís de Camões",1572,True,(16,38,54),(90,180,210),"ondas"),
    ("67740","iracema","Iracema","José de Alencar",1865,False,(20,44,34),(230,170,80),"folhas"),
    ("57001","papeis-avulsos","Papéis avulsos","Machado de Assis",1882,False,(44,34,22),(220,190,120),"folhas"),
    ("18220","a-cidade-e-as-serras","A cidade e as serras","Eça de Queiroz",1901,False,(34,42,36),(140,200,160),"serras"),
    ("42942","o-primo-basilio","O primo Basílio","Eça de Queiroz",1878,False,(46,24,30),(220,130,130),"arcos"),
    ("33056","historias-sem-data","Histórias sem data","Machado de Assis",1884,False,(26,30,48),(130,160,220),"circulos"),
    ("31347","contos-eca","Contos","Eça de Queiroz",None,False,(40,28,40),(200,150,200),"ondas"),
    ("69187","o-cortico","O Cortiço","Aluísio Azevedo",1890,False,(42,27,16),(166,61,30),"cortico"),
    ("67535","triste-fim-de-policarpo-quaresma","Triste Fim de Policarpo Quaresma","Lima Barreto",1915,False,(29,42,24),(46,107,52),"policarpo"),
    ("68541","o-ateneu","O Ateneu","Raul Pompeia",1888,False,(27,30,51),(53,64,110),"ateneu"),
    ("67724","o-guarani","O Guarani","José de Alencar",1857,False,(23,48,31),(30,107,69),"guarani"),
    ("67162","helena","Helena","Machado de Assis",1876,False,(46,27,46),(110,42,74),"helena"),
    ("16425","amor-de-perdicao","Amor de Perdição","Camilo Castelo Branco",1862,False,(36,26,36),(122,36,54),"perdicao"),
    ("31971","o-crime-do-padre-amaro","O Crime do Padre Amaro","Eça de Queiroz",1875,False,(32,36,28),(74,90,46),"padre"),
    ("44540","cinco-minutos","Cinco Minutos","José de Alencar",1856,False,(30,42,58),(49,85,110),"cinco"),
    ("17515","a-reliquia","A Relíquia","Eça de Queiroz",1887,False,(42,32,18),(138,90,24),"reliquia"),
    ("67780","iaia-garcia","Iaiá Garcia","Machado de Assis",1878,False,(42,30,40),(122,58,94),"iaia"),
    ("74475","a-escrava-isaura","A Escrava Isaura","Bernardo Guimarães",1875,False,(42,27,24),(142,59,42),"isaura"),
]

# ---------- modernização ----------
PALAVRAS = {
 "elle":"ele","ella":"ela","elles":"eles","ellas":"elas","delle":"dele","della":"dela",
 "delles":"deles","dellas":"delas","nelle":"nele","nella":"nela","nisto":"nisto",
 "hontem":"ontem","hoje":"hoje","dous":"dois","cousa":"coisa","cousas":"coisas",
 "mui":"muito","mui­to":"muito","outr'ora":"outrora","outrora":"outrora",
 "d'ahi":"daí","d'aqui":"daqui","d'alli":"dali","ahi":"aí","alli":"ali","cá":"cá",
 "chapéo":"chapéu","céo":"céu","véu":"véu","réo":"réu","troféo":"troféu",
 "idéa":"ideia","idéas":"ideias","assembléa":"assembleia","platéa":"plateia",
 "epopéa":"epopeia","odyssea":"odisseia","européa":"europeia",
 "póde":"pode","pódes":"podes","dá":"dá","vê":"vê","lê":"lê","crê":"crê",
 "tres":"três","mez":"mês","mezes":"meses","portuguez":"português","francez":"francês",
 "inglez":"inglês","burguez":"burguês","freguez":"freguês","camponez":"camponês",
 "brazileiro":"brasileiro","brazileira":"brasileira","brazil":"Brasil",
 "pariz":"Paris","cezar":"César","thereza":"Teresa","luiz":"Luís","luiza":"Luísa",
 "titulo":"título","capitulo":"capítulo","pagina":"página","ultimo":"último",
 "proximo":"próximo","publico":"público","musica":"música","fabrica":"fábrica",
 "medico":"médico","unico":"único","logico":"lógico","critica":"crítica",
 "politica":"política","epoca":"época","numero":"número","genero":"gênero",
 "especie":"espécie","serie":"série","misterio":"mistério","silencio":"silêncio",
 "principio":"princípio","exercicio":"exercício","servico":"serviço",
 "edificio":"edifício","beneficio":"benefício","sacrificio":"sacrifício",
 "noticia":"notícia","policia":"polícia","familia":"família","historia":"história",
 "memoria":"memória","gloria":"glória","vitoria":"vitória","materia":"matéria",
 "proprio":"próprio","contrario":"contrário","necessario":"necessário",
 "ordinario":"ordinário","extraordinario":"extraordinário","secretario":"secretário",
 "cançado":"cansado","cançada":"cansada","cançados":"cansados","cançar":"cansar",
 "succedeu":"sucedeu","succeder":"suceder","successo":"sucesso","successos":"sucessos",
 "accordando":"acordando","accordar":"acordar","accordo":"acordo",
 "mettesse":"metesse","metteu":"meteu","metter":"meter",
 "dizel-o":"dizê-lo","fazêl-o":"fazê-lo","vel-o":"vê-lo",
 "huma":"uma","hum":"um","huns":"uns","humas":"umas","he":"é","ha":"há",
 "á":"à","ás":"às","ao":"ao","aos":"aos",
 "vôo":"voo","vôos":"voos","lêem":"leem","vêem":"veem","crêem":"creem","dêem":"deem",
 "jôia":"joia","bóia":"boia","estréia":"estreia","assembléia":"assembleia",
 "freqüente":"frequente","freqüencia":"frequência","conseqüencia":"consequência",
 "tranqüilo":"tranquilo","tranqüila":"tranquila","lingüiça":"linguiça",
 "agüentar":"aguentar","eloqüente":"eloquente","delinqüente":"delinquente",
 "facto":"fato","factos":"fatos","acto":"ato","actos":"atos","exacto":"exato",
 "exacta":"exata","exactamente":"exatamente","contacto":"contato",
 "objecto":"objeto","objectos":"objetos","projecto":"projeto","aspecto":"aspecto",
 "acção":"ação","acções":"ações","direcção":"direção","excepção":"exceção",
 "adopção":"adoção","optimo":"ótimo","optima":"ótima","pessimo":"péssimo",
 "escripto":"escrito","escripta":"escrita","prompto":"pronto","prompta":"pronta",
 "solemne":"solene","damno":"dano","columna":"coluna","alumno":"aluno",
 "scena":"cena","scenas":"cenas","sciencia":"ciência","sciencias":"ciências",
 "scientifico":"científico","consciencia":"consciência","paciencia":"paciência",
 "experiencia":"experiência","apparencia":"aparência","existencia":"existência",
 "resistencia":"resistência","insistencia":"insistência","distancia":"distância",
 "importancia":"importância","circunstancia":"circunstância","substancia":"substância",
 "elegancia":"elegância","ignorancia":"ignorância","tolerancia":"tolerância",
 "bibliotheca":"biblioteca","theatro":"teatro","thesouro":"tesouro",
 "philosophia":"filosofia","photographia":"fotografia","phrase":"frase",
 "phrases":"frases","phantasia":"fantasia","propheta":"profeta","prophetas":"profetas",
 "christo":"Cristo","christão":"cristão","christãos":"cristãos","christianismo":"cristianismo",
 "catholico":"católico","catholica":"católica","cathedral":"catedral",
 "auctor":"autor","auctores":"autores","auctora":"autora","auctoridade":"autoridade",
 "biographica":"biográfica","biographico":"biográfico","noticia":"notícia",
 "successora":"sucessora","successor":"sucessor","filiaes":"filiais",
 "atalaia":"atalaia","atalaya":"atalaia","typo":"tipo","typos":"tipos",
 "systema":"sistema","estylo":"estilo","lyrio":"lírio","mysterio":"mistério",
 "cysne":"cisne","abyssmo":"abismo","abysmo":"abismo","sympathia":"simpatia",
 "sympathico":"simpático","antipathia":"antipatia","melancholia":"melancolia",
 "melancholico":"melancólico","hypocrisia":"hipocrisia","hypocrita":"hipócrita",
 "rhythm":"ritmo","rhythmo":"ritmo","gymnasio":"ginásio",
 "neptuno":"Netuno","antígua":"antiga","antiguo":"antigo",
 "prometia":"prometia","dilatando":"dilatando",
 "cancella":"cancela","compilámos":"compilamos","ficheiro":"arquivo",
 "episodios":"episódios","romantica":"romântica","romantico":"romântico",
 "queiroz":"Queiroz","queirós":"Queirós",
 "herva":"erva","hervas":"ervas","hombro":"ombro","hombros":"ombros",
 "honra":"honra","humilde":"humilde","humildade":"humildade",
 "janella":"janela","janellas":"janelas","estrella":"estrela","estrellas":"estrelas",
 "bella":"bela","bello":"belo","bellas":"belas","bellos":"belos",
 "castello":"castelo","castellos":"castelos","cabello":"cabelo","cabellos":"cabelos",
 "aquella":"aquela","aquelle":"aquele","aquellas":"aquelas","aquelles":"aqueles",
 "esta":"esta","este":"este","essa":"essa","esse":"esse",
 "commigo":"comigo","comtigo":"contigo","comsigo":"consigo",
 "diz-me":"diz-me","disse-me":"disse-me",
 "quasi":"quase","quási":"quase","depressa":"depressa","devagar":"devagar",
 "então":"então","entao":"então","tambem":"também","porem":"porém","alem":"além",
 "ninguem":"ninguém","alguem":"alguém","armazem":"armazém","parabens":"parabéns",
 "portugueza":"portuguesa","franceza":"francesa","ingleza":"inglesa",
 "cortez":"cortês","descortez":"descortês","marquez":"marquês","marqueza":"marquesa",
 "duquez":"duquês","japonez":"japonês","chineza":"chinesa","chinez":"chinês",
 "holandez":"holandês","escocês":"escocês","dinamarquez":"dinamarquês",
 "vez":"vez","fez":"fez","dez":"dez","xadrez":"xadrez","talvez":"talvez",
 "atraz":"atrás","atravez":"através","atraves":"através","depois":"depois",
 "mais":"mais","pais":"país","paiz":"país","raiz":"raiz","juiz":"juiz","juizes":"juízes",
 "saude":"saúde","saudes":"saúdes","virtude":"virtude","juventude":"juventude",
 "miudo":"miúdo","miuda":"miúda","conteudo":"conteúdo","ruido":"ruído",
 "periodo":"período","diario":"diário","salario":"salário","armario":"armário",
 "contrário":"contrário","voluntario":"voluntário","necessário":"necessário",
 "impossivel":"impossível","possivel":"possível","terrivel":"terrível",
 "horrivel":"horrível","visivel":"visível","sensivel":"sensível","incrivel":"incrível",
 "facil":"fácil","dificil":"difícil","util":"útil","inutil":"inútil","futil":"fútil",
 "docil":"dócil","agil":"ágil","fragil":"frágil","movel":"móvel","imovel":"imóvel",
 "amavel":"amável","admiravel":"admirável","notavel":"notável","estavel":"estável",
 "responsavel":"responsável","inevitavel":"inevitável","provavel":"provável",
 "saudavel":"saudável","agradavel":"agradável","desagradavel":"desagradável",
 "caracter":"caráter","caracteres":"caracteres","espectaculo":"espetáculo",
 "obstaculo":"obstáculo","circulo":"círculo","seculo":"século","seculos":"séculos",
 "artigo":"artigo","perigo":"perigo","castigo":"castigo",
 "arvore":"árvore","arvores":"árvores","passaro":"pássaro","passaros":"pássaros",
 "lampada":"lâmpada","camara":"câmara","camera":"câmera","mascara":"máscara",
 "lagrima":"lágrima","lagrimas":"lágrimas","ultima":"última","ultimas":"últimas",
 "intimo":"íntimo","intima":"íntima","maximo":"máximo","minimo":"mínimo",
 "optimo":"ótimo","pessima":"péssima","proxima":"próxima","proximas":"próximas",
 "publica":"pública","musicas":"músicas","fabulas":"fábulas","fabula":"fábula",
 "formula":"fórmula","celula":"célula","cupula":"cúpula","pilula":"pílula",
 "espirito":"espírito","espiritos":"espíritos","merito":"mérito","credito":"crédito",
 "deposito":"depósito","proposito":"propósito","exercito":"exército",
 "syllaba":"sílaba","syllabas":"sílabas","grammatica":"gramática",
 "arithmetica":"aritmética","mathematica":"matemática","politicas":"políticas",
 "dous":"dois","duas":"duas","ambos":"ambos",
 "vossa":"vossa","vosso":"vosso","vossas":"vossas","vossos":"vossos",
 "mister":"mistér","mester":"mister",
 "d'antes":"dantes","dantes":"dantes","antes":"antes",
 "porque":"porque","porquê":"porquê","por que":"por que",
 "senão":"senão","senao":"senão","se não":"se não",
 "decerto":"decerto","certo":"certo",
 "enquanto":"enquanto","entretanto":"entretanto","todavia":"todavia",
 "contudo":"contudo","porém":"porém","logo":"logo","pois":"pois",
 "ora":"ora","eis":"eis","eis-me":"eis-me",
 "diz":"diz","dizem":"dizem","dizia":"dizia","diziam":"diziam",
 "faz":"faz","fazem":"fazem","fazia":"fazia",
 "quer":"quer","querem":"querem","queria":"queria",
 "pode":"pode","podem":"podem","podia":"podia","podiam":"podiam",
 "deve":"deve","devem":"devem","devia":"devia",
 "sabe":"sabe","sabem":"sabem","sabia":"sabia",
 "vem":"vem","vêm":"vêm","vinha":"vinha","vinham":"vinham",
 "tem":"tem","têm":"têm","tinha":"tinha","tinham":"tinham",
 "está":"está","estão":"estão","estava":"estava","estavam":"estavam",
 "é":"é","são":"são","era":"era","eram":"eram","foi":"foi","foram":"foram",
 "vai":"vai","vão":"vão","ia":"ia","iam":"iam",
 "dá":"dá","dão":"dão","dava":"dava","davam":"davam",
 "vê":"vê","veem":"veem","via":"via","viam":"viam",
 "lê":"lê","leem":"leem","lia":"lia","liam":"liam",
 "crê":"crê","creem":"creem","cria":"cria",
 "põe":"põe","põem":"põem","punha":"punha",
 "traz":"traz","trazem":"trazem","trazia":"trazia",
 "cai":"cai","caem":"caem","caía":"caía","saí":"saí","sai":"sai","saem":"saem",
 "ouve":"ouve","ouvem":"ouvem","ouvia":"ouvia",
 "ri":"ri","riem":"riem","ria":"ria","riam":"riam","sorri":"sorri","sorria":"sorria",
 "foge":"foge","fogem":"fogem","fugia":"fugia",
 "segue":"segue","seguem":"seguem","seguia":"seguia",
 "sente":"sente","sentem":"sentem","sentia":"sentia",
 "dorme":"dorme","dormem":"dormem","dormia":"dormia",
 "morre":"morre","morrem":"morrem","morria":"morria",
 "vive":"vive","vivem":"vivem","vivia":"vivia",
 "ama":"ama","amam":"amam","amava":"amava",
 "olha":"olha","olham":"olham","olhava":"olhava",
 "fala":"fala","falam":"falam","falava":"falava",
 "pensa":"pensa","pensam":"pensam","pensava":"pensava",
 "sente-se":"sente-se","levanta-se":"levanta-se","senta-se":"senta-se",
}
# remove entradas identidade (mantém só trocas reais)
PALAVRAS = {k:v for k,v in PALAVRAS.items() if k.lower()!=v.lower()}

PALAVRAS.update({"lobrego":"lôbrego","lageado":"lajeado","lageada":"lajeada","marmores":"mármores","marmore":"mármore","antecamara":"antecâmara","divans":"divãs","divan":"divã","metalicos":"metálicos","metalico":"metálico","pésinho":"pezinho","pesinho":"pezinho","india":"Índia","téla":"tela","tela":"tela","agoa":"água","agoas":"águas","bemfica":"Benfica","sumptuoso":"suntuoso","sumptuosa":"suntuosa","sumptuosos":"suntuosos","suntuoso":"suntuoso",
 "visinhos":"vizinhos","visinho":"vizinho","habitos":"hábitos","habito":"hábito",
 "anecdota":"anedota","anecdotas":"anedotas","petropolis":"Petrópolis","rhenania":"Renânia",
 "vae":"vai","vaes":"vais","dicionarios":"dicionários","poz":"pôs","veiu":"veio",
 "tiral-os":"tirá-los","tiral-a":"tirá-la","dizel-o":"dizê-lo","fazêl-o":"fazê-lo",
 "jacintho":"Jacinto","sophia":"Sofia","affonso":"Afonso","villaça":"Vilaça",
 "benedicta":"Benedit a".replace(" ",""),"joanna":"Joana","marianna":"Mariana","baptista":"Batista",
 "aquillo":"aquilo","daquillo":"daquilo","naquillo":"naquilo","disto":"disto","disso":"disso",
 "annos":"anos","anno":"ano","fallar":"falar","fallou":"falou","fallava":"falava","fallando":"falando","falla":"fala",
 "effeito":"efeito","effeitos":"efeitos","bocca":"boca","occasião":"ocasião","occasiões":"ocasiões",
 "immediatamente":"imediatamente","immediato":"imediato","cavallo":"cavalo","cavallos":"cavalos",
 "pallido":"pálido","pallida":"pálida","excellente":"excelente","excellentes":"excelentes",
 "jornaes":"jornais","taes":"tais","quaes":"quais","olivaes":"olivais","ideaes":"ideais",
 "escriptorio":"escritório","victoria":"vitória","pelle":"pele","collo":"colo",
 "official":"oficial","officiaes":"oficiais","grillo":"grilo","villa":"vila","villas":"vilas",
 "appareceu":"apareceu","apparecia":"aparecia","apparecer":"aparecer","apparece":"aparece",
 "sophá":"sofá","belleza":"beleza","velludo":"veludo","collete":"colete",
 "immovel":"imóvel","immoveis":"imóveis","immensamente":"imensamente","immenso":"imenso",
 "acrescentou":"acrescentou","desceu":"desceu","descer":"descer",
 "herva":"erva","hombro":"ombro","d'onde":"de onde","d'um":"de um","d'uma":"de uma",
 "n'um":"num","n'uma":"numa","d'este":"deste","d'esta":"desta","d'esse":"desse","d'essa":"dessa",
 "d'aquelle":"daquele","d'aquella":"daquela","n'aquelle":"naquele","n'aquella":"naquela",
 "p'ra":"para","pra":"para","pro":"para o","pros":"para os",
 "mui":"muito","mui­tos":"muitos","sómente":"somente","somente":"somente",
 "unica":"única","unicas":"únicas","unico":"único","unicos":"únicos",
 "ultimamente":"ultimamente","proximamente":"proximamente",
 "cômodo":"cômodo","comodo":"cômodo","comoda":"cômoda","comodos":"cômodos",
 "sêco":"seco","sêca":"seca","sêcos":"secos","mêdo":"medo","cêdo":"cedo",
 "lêdo":"ledo","quêdo":"quedo","sôbre":"sobre","sôbres":"sobres",
 "dôr":"dor","côr":"cor","flôr":"flor","flôres":"flores","amôr":"amor",
 "senhôr":"senhor","doutôr":"doutor","professôr":"professor",
 "interêsse":"interesse","interêsses":"interesses","comêço":"começo","comêços":"começos",
 "espêlho":"espelho","consêlho":"conselho","consêlhos":"conselhos","vêlho":"velho","vêlha":"velha",
 "têlha":"telha","orêlha":"orelha","orêlhas":"orelhas","abêlha":"abelha",
 "certeza":"certeza","tristeza":"tristeza","pobreza":"pobreza","riqueza":"riqueza",
 "franqueza":"franqueza","delicadeza":"delicadeza","natureza":"natureza",
 "cabeça":"cabeça","começa":"começa","começou":"começou",
 "coraçao":"coração","coracao":"coração","naçao":"nação","razao":"razão",
 "mao":"mão","maos":"mãos","irmao":"irmão","irmaos":"irmãos","irma":"irmã","irmas":"irmãs",
 "entao":"então","tambem":"também","porem":"porém","alem":"além","ninguem":"ninguém",
 "alguem":"alguém","armazem":"armazém","parabens":"parabéns","bens":"bens",
 "cem":"cem","sem":"sem","quem":"quem","bem":"bem","tem":"tem","vem":"vem",
 "dizem":"dizem","fazem":"fazem","querem":"querem","podem":"podem","devem":"devem",
 "sabem":"sabem","ouvem":"ouvem","veem":"veem","leem":"leem","creem":"creem",
 "estao":"estão","sao":"são","vao":"vão","dao":"dão","estão":"estão",
 "capitão":"capitão","capitao":"capitão","capitaes":"capitães",
 "alemaes":"alemães","irmaes":"irmães","maes":"mães","paes":"pais","pães":"pães",
 "cães":"cães","caes":"cães","alemães":"alemães",
 "portuguezes":"portugueses","francezes":"franceses","inglezes":"ingleses",
 "marquezes":"marqueses","burguezes":"burgueses","camponezes":"camponeses",
 "freguezes":"fregueses","japonezes":"japoneses","chinezes":"chineses",
 "vezes":"vezes","mezes":"meses","raizes":"raízes","juizes":"juízes",
 "felizes":"felizes","capazes":"capazes","audazes":"audazes",
 "atravez":"através","através":"através","atras":"atrás","atrás":"atrás",
 "depois":"depois","antes":"antes","durante":"durante","mediante":"mediante",
 "perante":"perante","consoante":"consoante","bastante":"bastante",
 "interessante":"interessante","importante":"importante","constante":"constante",
 "elegante":"elegante","distante":"distante","semelhante":"semelhante",
 "seguinte":"seguinte","presente":"presente","ausente":"ausente","recente":"recente",
 "frequente":"frequente","frequentes":"frequentes","evidente":"evidente",
 "paciente":"paciente","pacientes":"pacientes","cliente":"cliente","clientes":"clientes",
 "estudante":"estudante","estudantes":"estudantes","habitante":"habitante",
 "viajante":"viajante","viajantes":"viajantes","amante":"amante","amantes":"amantes",
 "instante":"instante","instantes":"instantes","gigante":"gigante","gigantes":"gigantes",
 "brilhante":"brilhante","cintilante":"cintilante","vibrante":"vibrante",
 "diamante":"diamante","diamantes":"diamantes","elefante":"elefante",
})
PALAVRAS = {k:v for k,v in PALAVRAS.items() if k.lower()!=v.lower()}

PALAVRAS.update({
 "polycarpo":"Policarpo","atheneu":"Ateneu","guarany":"Guarani","pery":"Peri","cecy":"Ceci",
 "cecilia":"Cecília","yayá":"Iaiá","camillo":"Camilo","castello":"Castelo","manoel":"Manuel",
 "marianna":"Mariana","aluizio":"Aluísio","chrispim":"Crispim","patrocinio":"Patrocínio",
 "jerusalem":"Jerusalém","egypto":"Egito","palestina":"Palestina","syria":"Síria",
 "pae":"pai","paes":"pais","mãi":"mãe","mae":"mãe","meo":"meu","teo":"teu","seo":"seu",
 "creado":"criado","creada":"criada","creados":"criados","creadas":"criadas",
 "emfim":"enfim","afim":"a fim","sahir":"sair","cahir":"cair","trahir":"trair",
 "sahida":"saída","sahidas":"saídas","cahida":"caída","cahidas":"caídas",
 "vião":"viam","davão":"davam","querião":"queriam","sabião":"sabiam","pod ião":"podiam",
 "fallavão":"falavam","ligavão":"ligavam","exprimião":"exprimiam","ameaçavão":"ameaçavam",
 "aconselhavão":"aconselhavam","toleravão":"toleravam","captivão":"cativam","adorão":"adoram",
 "anniversario":"aniversário","cemiterio":"cemitério","dedicatoria":"dedicatória",
 "viuva":"viúva","illusoes":"ilusões","funccionario":"funcionário","funccionarios":"funcionários",
 "omnibus":"ônibus","andarahy":"Andaraí","rocio":"Rocio","relogio":"relógio","pendula":"pêndula",
 "historia":"história","anecdota":"anedota","monotonas":"monótonas","insípida":"insípida",
 "circumstancia":"circunstância","attracção":"atração","illusão":"ilusão","obscuridão":"escuridão",
 "mãozinha":"mãozinha","mãosinha":"mãozinha","espadua":"espádua","avelludada":"aveludada",
 "impossivel":"impossível","facil":"fácil","difficil":"difícil","util":"útil",
 "scene":"cena","scenario":"cenário","scenas":"cenas","catastrophe":"catástrofe",
 "aymorés":"aimorés","aymore":"aimoré","indio":"índio","indios":"índios","india":"Índia",
 "parahyba":"Paraíba","paquequer":"Paquequer","orgãos":"Órgãos","mananciaes":"mananciais",
 "leguas":"léguas","varzea":"várzea","magestosamente":"majestosamente","vassallo":"vassalo",
 "tributario":"tributário","belleza":"beleza","selvatica":"selvática","hymno":"hino",
 "deos":"Deus","christão":"cristão","epilogo":"epílogo","tregoa":"trégua","desobediencia":"desobediência",
 "sacrificio":"sacrifício","revelação":"revelação","genio":"gênio","vilania":"vilania",
 "precipicio":"precipício","chacara":"chácara","carmelita":"carmelita",
 "polycarpo":"Policarpo","quaresma":"Quaresma","sossego":"Sossego","saúvas":"saúvas",
 "tupy":"tupi","guarany":"Guarani","lingua":"língua","official":"oficial",
 "atheneu":"Ateneu","chronica":"crônica","saudades":"saudades","aristarco":"Aristarco",
 "sergio":"Sérgio","refeitorio":"refeitório","exercicios":"exercícios",
 "amaro":"Amaro","leiria":"Leiria","joaneira":"Joaneira","amelia":"Amélia",
 "bazilio":"Basílio","reliquia":"Relíquia","mandarim":"Mandarim","correspondencia":"correspondência",
 "fradique":"Fradique","attenção":"atenção","critica":"crítica","imitação":"imitação",
 "idéa":"ideia","personagens":"personagens","suggerira":"sugerira","razões":"razões",
 "correcto":"correto","correcta":"correta","subalterna":"subalterna","insufficiente":"insuficiente",
 "cerebro":"cérebro","fórmas":"formas","abbade":"abade","veneravel":"venerável",
 "elyseos":"Elíseos","sombras":"sombras","fluctuando":"flutuando","nevoa":"névoa",
 "marcellus":"Marcelo","supernatural":"sobrenatural","exactidão":"exatidão",
 "episodio":"episódio","allegorico":"alegórico","iniciação":"iniciação",
 "mystica":"mística","solidão":"solidão","valle":"vale","abraza do":"abrasado",
 "paraiso":"paraíso","consciencia":"consciência","sacerdocio":"sacerdócio",
 "existencia":"existência","aldeia":"aldeia","mysterioso":"misterioso",
 "sciencia":"ciência","mutua":"mútua","vergonha":"vergonha","subita":"súbita",
 "folhagens":"folhagens","theocratica":"teocrática","archanjo":"arcanjo",
 "extincção":"extinção","virilidade":"virilidade","asceta":"asceta",
 "d'humano":"de humano","côr":"cor","asperge":"asperge","responsa":"responsa",
 "esquife":"esquife","asphyxiou":"asfixiou",
 "isaura":"Isaura","guimarães":"Guimarães","campos":"Campos","goitacases":"Goitacases",
 "paraiba":"Paraíba","fazenda":"fazenda","escrava":"escrava","senhora":"senhora",
 "malvina":"Malvina","leoncio":"Leôncio","alvaro":"Álvaro","henrique":"Henrique",
 "cortiço":"cortiço","estalagem":"estalagem","romão":"Romão","bertoleza":"Bertoleza",
 "rita":"Rita","baiana":"Baiana","jeronymo":"Jerônimo","pombinha":"Pombinha",
 "helena":"Helena","estacio":"Estácio","ursula":"Úrsula","camargo":"Camargo",
 "melchior":"Melchior","andarahy":"Andaraí","apoplexia":"apoplexia","cochilar":"cochilar",
 "voltarete":"voltarete","desembargador":"desembargador","enterro":"enterro",
 "concorridos":"concorridos","moradores":"moradores","acompanharam":"acompanharam",
 "representadas":"representadas","primeiras":"primeiras","classes":"classes",
 "sociedade":"sociedade","conselheiro":"conselheiro","figurasse":"figurasse",
 "nenhum":"nenhum","grande":"grande","cargo":"cargo","estado":"estado",
 "occupava":"ocupava","elevado":"elevado","logar":"lugar","relações":"relações",
 "adquiridas":"adquiridas","cabedaes":"cabedais","educação":"educação",
 "qualidades":"qualidades","pessoaes":"pessoais",
 "valeria":"Valéria","garcia":"Garcia","luiz":"Luís","lina":"Lina",
 "collegio":"colégio","meninas":"meninas","chamassem":"chamassem",
 "houvesse":"houvesse","egual":"igual","accrescentavam":"acrescentavam",
 "appellido":"apelido","familia":"família","delgada":"delgada","travessa":"travessa",
 "possui a":"possuía","movimentos":"movimentos","subitos":"súbitos","incoherentes":"incoerentes",
 "andorinha":"andorinha",
 "simão":"Simão","tereza":"Teresa","botelho":"Botelho","domingos":"Domingos",
 "correia":"Correia","mesquita":"Mesquita","menezes":"Menezes","fidalgo":"fidalgo",
 "prefacio":"Prefácio","cartorio":"cartório","cadeas":"cadeias","relação":"Relação",
 "porto":"Porto","entradas":"entradas","presos":"presos","folhas":"folhas",
 "seguinte":"seguinte","antonio":"Antônio","chamar-se":"chamar-se","solteiro":"solteiro",
 "estudante":"estudante","universidade":"universidade","coimbra":"Coimbra",
 "natural":"natural","cidade":"cidade","lisboa":"Lisboa","assistente":"assistente",
 "occasião":"ocasião","prisão":"prisão","vizeu":"Viseu","idade":"idade",
 "dezoito":"dezoito","annos":"anos","filho":"filho","rita":"Rita",
 "preciosa":"Preciosa","caldeirão":"Caldeirão","castello-branco":"Castelo-Branco",
 "estatura":"estatura","ordinaria":"ordinária","cara":"cara","redonda":"redonda",
 "olhos":"olhos","castanhos":"castanhos","cabello":"cabelo","barba":"barba",
 "preta":"preta","vestido":"vestido","jaqueta":"jaqueta","baetão":"baetão",
 "azul":"azul","collete":"colete","fustão":"fustão","pintado":"pintado",
 "calça":"calça","panno":"pano","pedrez":"pedrês","assento":"assento",
 "assignei":"assinei","filippe":"Filipe","moreira":"Moreira","dias":"Dias",
 "margem":"margem","esquerda":"esquerda","escripto":"escrito",
 "india":"Índia","março":"março","fiar":"fiar","demasiadamente":"demasiadamente",
 "sensibilidade":"sensibilidade","leitor":"leitor","degredo":"degredo",
 "moço":"moço","fazer":"fazer","dó":"dó","arrebol":"arrebol",
 "dourado":"dourado","escarlate":"escarlate","manhã":"manhã","vida":"vida",
 "louçanias":"louçanias","coração":"coração","sonha":"sonha","fructos":"frutos",
 "embalsama":"embalsama","perfume":"perfume","flôres":"flores","passagem":"passagem",
 "seio":"seio","braços":"braços","mãe":"mãe","beijos":"beijos","irmãs":"irmãs",
 "caricias":"carícias","dôces":"doces","virgem":"virgem","abre":"abre",
 "lado":"lado","flôr":"flor","mesma":"mesma","sazão":"sazão","aromas":"aromas",
 "hora":"hora","degradado":"degradado","patria":"pátria","amor":"amor",
 "nunca":"nunca","ceo":"céu","portugal":"Portugal","liberdade":"liberdade",
 "irmãos":"irmãos","rehabilitação":"reabilitação","dignidade":"dignidade",
 "amigo":"amigo","triste":"triste","leitora":"leitora","dissessem":"dissessem",
 "linha":"linha","historia":"história","choraria":"choraria","olhos":"olhos",
 "enchutos":"enxutos","ouvil-a":"ouvi-la","mulher":"mulher","creatura":"criatura",
 "formada":"formada","branduras":"branduras","piedade":"piedade","carinhosa":"carinhosa",
 "amiga":"amiga","infelizes":"infelizes","choraria":"choraria","soubesse":"soubesse",
 "dizer":"dizer","doloroso":"doloroso","sobresalto":"sobressalto","causaram":"causaram",
 "proposito":"propósito","procuradas":"procuradas","lidas":"lidas","amargura":"amargura",
 "respeito":"respeito","odio":"ódio","tempo":"tempo","verão":"verão",
 "perdoavel":"perdoável","acarear":"acarear","enojos":"enojos","frios":"frios",
 "julgadores":"julgadores","sentenças":"sentenças","lavrar":"lavrar",
 "falsa":"falsa","virtude":"virtude","homens":"homens","feitos":"feitos",
 "barbaros":"bárbaros","honra":"honra",
})
PALAVRAS = {k:v for k,v in PALAVRAS.items() if k.lower()!=v.lower()}

PALAVRAS.update({
 "sahindo":"saindo","typographica":"tipográfica","municipio":"município","goitacases":"Goitacazes",
 "sentio":"sentiu","vio":"viu","ouvio":"ouviu","cahio":"caiu","abrio":"abriu","sahio":"saiu",
 "sorrio":"sorriu","dirigio":"dirigiu","conseguio":"conseguiu","pedio":"pediu","partio":"partiu",
 "acudio":"acudiu","seguio":"seguiu","descobrio":"descobriu","surgio":"surgiu","fugio":"fugiu",
 "servio":"serviu","cingio":"cingiu","repetio":"repetiu","vestio":"vestiu","mentio":"mentiu",
 "dormio":"dormiu","subio":"subiu","despio":"despiu","ferio":"feriu","engolio":"engoliu",
 "fôra":"fora","vêr":"ver","pôz":"pôs","côro":"coro","canôa":"canoa","incendio":"incêndio",
 "dôres":"dores","sabio":"sábio","seminario":"seminário","delirio":"delírio","remedio":"remédio",
 "oficio":"ofício","negocio":"negócio","auxilio":"auxílio","breviario":"breviário","prêso":"preso",
 "sitio":"sítio","imperio":"império","sinhô":"senhor","sêco":"seco","sêca":"seca",
 "embriaguês":"embriaguez","rosario":"rosário","suplicio":"suplício","comercio":"comércio",
 "vigario":"vigário","prestigio":"prestígio","côres":"cores","algôz":"algoz","sepulchro":"sepulcro",
 "dormitorio":"dormitório","santuario":"santuário","hospicio":"hospício","discipulos":"discípulos",
 "discipulo":"discípulo","condiscipulo":"condiscípulo","cadêa":"cadeia","cadêas":"cadeias",
 "galilêa":"Galileia","judêa":"Judeia","oratorio":"oratório","havião":"haviam","fazião":"faziam",
 "podião":"podiam","parecião":"pareciam","devião":"deviam","ião":"iam","conhecião":"conheciam",
 "ignorão":"ignoram","fallão":"falam","natario":"Natário","procopio":"Procópio","ayres":"Aires",
 "dionysia":"Dionísia","ruy":"Rui","raymundo":"Raimundo","silverio":"Silvério","osorio":"Osório",
 "gouvêa":"Gouveia","paraguay":"Paraguai","anastacio":"Anastácio","sylvino":"Silvino",
 "venancio":"Venâncio","manlio":"Mânlio","liborio":"Libório","florencio":"Florêncio",
 "inocencio":"Inocêncio","roberio":"Robério","economisou":"economizou","ganhára":"ganhara",
 "duzia":"dúzia","socio":"sócio","benemerito":"benemérito","regimen":"regime","domestico":"doméstico",
 "fóra":"fora","artificio":"artifício","sóes":"sóis","radicaes":"radicais","consequencias":"consequências",
 "visionario":"visionário","socego":"sossego","adulterio":"adultério","cincoenta":"cinquenta",
 "deixal-a":"deixá-la","snr":"Sr.","compôr":"compor","lucida":"lúcida","vesperas":"vésperas",
 "incomparavel":"incomparável","bemaventurança":"bem-aventurança","invalidos":"Inválidos",
 "contigua":"contígua","adeos":"adeus","ciumes":"ciúmes","envial-a":"enviá-la","visital-as":"visitá-las",
 "agradal-o":"agradá-lo","entêrro":"enterro","cêrca":"cerca","melancholicamente":"melancolicamente",
 "lugubre":"lúgubre","cerimonia":"cerimônia","tipografica":"tipográfica","benevolencia":"benevolência",
 "divida":"dívida","tedio":"tédio","hervada":"ervada","hervarem":"ervarem","diluvio":"dilúvio",
 "povoára":"povoara","chronistas":"cronistas","chronica":"crônica","christão":"cristão",
 "mão":"mão","máo":"mau","scritum":"scriptum","post":"pós","inumeras":"inúmeras",
 "fôra":"fora","aspectos":"aspectos","fisionomia":"fisionomia","clima":"clima",
 "genelicio":"genelício","bibelot":"bibelô","golias":"Golias","trovador":"trovador",
 "patriotas":"patriotas","boqueirão":"boqueirão","afilhada":"afilhada",
})
PALAVRAS = {k:v for k,v in PALAVRAS.items() if k.lower()!=v.lower()}

EXCECOES_SC = {"nascer","nasceu","nasce","nascem","nasci","nascido","nascida","crescer","cresceu","cresce","descer","desceu","desce","conhecer","conheceu","conhece","parecer","pareceu","parece","acontecer","aconteceu","acontece","amanhecer","anoitecer","envelhecer","esquecer","esqueceu","oferecer","ofereceu","merecer","mereceu","obedecer","obedeceu","permanecer","permaneceu","pertencer","pertenceu","reconhecer","reconheceu","aparecer","apareceu","desaparecer","desapareceu","florescer","padecer","aborrecer","aborreceu","estremecer","estremeceu","empalidecer","empalideceu","enlouquecer","enlouqueceu","entristecer","adormecer","adormeceu","amanheceu","anoiteceu"}

MANTER = {"pacto","pactos","impacto","invicto","invicta","aspecto","aspectos","corrupto","corrupta","corruptos","corruptas","corruptores","rapto","apto","apta","preceptos","néctar","láctea","lácteo","lácteas","jacto","jactante","ptolomeu","pactolo","bactra","carro","carros","terra","terras","serra","serras","guerra","guerras","passo","passos","massa","osso","ossos","nosso","nossa","nossos","nossas","vosso","vossa","esse","essa","esses","essas","isso","assim","passar","passou","passava","passando","chegar","chegou","chegava","terraço"}
def modernizar_palavra(w):
    low = w.lower()
    if low in MANTER: return w
    if low in PALAVRAS:
        r = PALAVRAS[low]
    else:
        r = low
        # padrões seguros
        r = r.replace("ph","f").replace("th","t").replace("chr","cr").replace("chl","cl")
        if "y" in r and not re.search(r"^[A-Z]", w):
            r = r.replace("y","i")
        r = re.sub(r"([bcdfglmnpt])\1", r"\1", r)  # consoante dobrada (não rr/ss)
        r = r.replace("cc","c").replace("cç","ç")
        r = re.sub(r"ct(?=[aeiouáéíóú])", "t", r) if low not in ("pacto","pactos","impacto","contacto","invicto","invicta","aspecto","aspectos","corrupto","corrupta","corruptos","corruptores","rapto","apto","apta","preceptos","néctar","láctea","lácteo","jacto","jactante","ptolomeu","pactolo","bactra","sumptuoso","sumptuosa") else r
        if low == "contacto": r = "contato"
        r = re.sub(r"pt(?=[aeiou])", "t", r) if low not in ("apto","apta","rapto","preceptos","néctar","láctea","lácteo","ptolomeu") else r
        r = r.replace("mn","n")
        if low not in EXCECOES_SC:
            r = re.sub(r"^sc(?=[ei])", "c", r)
            r = re.sub(r"sc(?=[ei])", "c", r) if low.startswith(("sci","sce")) else r
        r = r.replace("ü","u")
        r = r.replace("éa","eia").replace("éas","eias")
        r = r.replace("ôo","oo").replace("êe","ee")
        r = re.sub(r"éi(?=[aeiou])", "ei", r)
        r = re.sub(r"ez$", "ês", r) if low.endswith(("guez","cez","nez","quez")) else r
        if low.endswith("ião") and low not in ("sião","tabelião","cristão"):
            r = r[:-3] + "iam"
        if low.endswith(("avão","evão","ivão")):
            r = r[:-3] + "vam"
        r = re.sub(r"aes$", "ães", r)
        r = r.replace("ão","ão")
    # restaura caixa
    if w.isupper() and len(w)>1:
        return r.upper()
    if w[:1].isupper():
        return r[:1].upper()+r[1:]
    return r

VERSO_OK = {
 "antígua":"antiga","neptuno":"Netuno","neptunino":"netunino","neptunina":"netunina",
 "tethys":"Tétis","ceptro":"cetro","egipto":"Egito","sumptuoso":"suntuoso","sumptuosa":"suntuosa",
 "sumptuosos":"suntuosos","antarctico":"Antártico","antarcticos":"Antárticos","arcturo":"Arturo",
 "octaviano":"Otaviano","octávio":"Otávio","ennobrece":"enobrece","ennobrecido":"enobrecido",
 "tracto":"trato","vêem":"veem","dêem":"deem","crêem":"creem","antevêem":"anteveem",
 "européias":"europeias","hebréia":"hebreia","hebréio":"hebreio","larisséia":"larisseia",
 "jóias":"joias","tróia":"Troia","heróicos":"heroicos","quási":"quase","ruido":"ruído",
 "omnipotente":"onipotente",
}
def modernizar_verso(texto):
    def troca(m):
        w=m.group(0); r=VERSO_OK.get(w.lower())
        if not r: return w
        if w[:1].isupper(): return r[:1].upper()+r[1:]
        return r
    return re.sub(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", troca, texto)

def modernizar(texto):
    # travessão de diálogo -- vira —
    texto = re.sub(r"(?m)^--", "— ", texto)
    texto = texto.replace(" -- ", " — ")
    texto = re.sub(r"_([^_]{1,80})_", r"\1", texto)
    texto = re.sub(r"\bn'agoa\b", "na água", texto, flags=re.I)
    texto = re.sub(r"\bd'([aeiouáéíóú])", r"de \1", texto, flags=re.I)
    texto = re.sub(r"\b([Nn])'([aeiouáéíóú])", lambda m: m.group(1) + m.group(2), texto)
    def troca(m):
        return modernizar_palavra(m.group(0))
    return re.sub(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:['’][A-Za-zÀ-ÖØ-öø-ÿ]+)?", troca, texto)

# ---------- estrutura ----------
def limpar_bruto(bruto):
    t = bruto.replace("\r\n","\n").replace("\r","\n")
    i = re.search(r"\*\*\* START OF (THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n", t, re.I)
    if i: t = t[i.end():]
    f = re.search(r"\*\*\* END OF (THE|THIS) PROJECT GUTENBERG EBOOK", t, re.I)
    if f: t = t[:f.start()]
    return t.strip()

def _desde(texto, padrao):
    m = re.search(padrao, texto, re.M | re.I)
    return texto[m.start():] if m else texto

def _ate(texto, padrao):
    m = re.search(padrao, texto, re.M | re.I)
    return texto[:m.start()] if m else texto

def preparar_texto(livro_id, texto):
    """Corta folha de rosto, índice, créditos de transcrição e erratas.
    O livro começa onde a obra começa; prefácio/nota do autor ficam."""
    if livro_id == "69187":      # O Cortiço: índice -> capítulo I
        texto = _desde(texto, r"^INDICE\s*$")
        texto = re.sub(r"^INDICE\s*(?:\s*CAPITULO\s+[IVX]+\s*)+", "I\n\n", texto, flags=re.M)
    elif livro_id == "67535":    # Policarpo: dedicatória/epígrafe fora, obra dentro
        texto = _desde(texto, r"^(?-i:PRIMEIRA PARTE)\s*$")
    elif livro_id == "68541":    # O Ateneu: índice -> capítulo I
        texto = _desde(texto, r"^INDICE\s*$")
        texto = re.sub(r"^INDICE\s*(?:\s*CAPITULO\s+[IVX]+\s*)+", "CAPITULO I\n\n", texto, flags=re.M)
    elif livro_id == "67162":    # Helena
        texto = _desde(texto, r"^INDICE\s*$")
        texto = re.sub(r"^INDICE\s*(?:\s*CAPITULO\s+[IVX]+\s*)+", "CAPITULO I\n\n", texto, flags=re.M)
    elif livro_id == "16425":    # Amor de Perdição: prefácio do autor fica
        texto = _desde(texto, r"^PREFACIO\.\s*$")
        texto = _ate(texto, r"^Encadernação\b")
        texto = re.sub(r"^FIM\.\s*$", "NOTA", texto, flags=re.M)
    elif livro_id == "31971":    # Padre Amaro: nota do autor fica, errata sai
        texto = _desde(texto, r"^NOTA\s*$")
        texto = _ate(texto, r"^Lista de erros corrigidos\s*$")
    elif livro_id == "44540":    # Cinco Minutos
        texto = _desde(texto, r"^A D\*\*\*\s*$")
        texto = _ate(texto, r"^Lista de erros corrigidos\s*$")
    elif livro_id == "17515":    # A Relíquia: prólogo é a abertura
        texto = _desde(texto, r"^Decidi compôr\b")
        texto = "PRÓLOGO\n\n" + texto
        texto = _ate(texto, r"^Porto: 1887--")
    elif livro_id == "67780":    # Iaiá Garcia
        texto = _desde(texto, r"^INDICE\s*$")
        texto = re.sub(r"^INDICE\s*(?:\s*CAPITULO\s+[IVX]+\s*)+", "I\n\n", texto, flags=re.M)
    elif livro_id == "40409":    # Os Maias
        texto = _desde(texto, r"^I\s*\n\s*A casa que os Maias\b")
        texto = re.sub(r"FIM DO PRIMEIRO VOLUME.*?^I\s*\n\s*Na manhã seguinte", "I\n\nNa manhã seguinte", texto, flags=re.M | re.S)
        texto = re.sub(r"^FIM DO SEGUNDO VOLUME\s*$", "", texto, flags=re.M)
    elif livro_id == "42942":    # O primo Basílio
        texto = _desde(texto, r"^I\s*\n\s*Tinham dado onze horas\b")
    elif livro_id == "74475":    # A Escrava Isaura
        texto = _desde(texto, r"^\s*INDICE\s*$")
        texto = re.sub(r"^\s*INDICE\s*(?:\s*Capitulo\s+[IVX]+\.\s*)+", "CAPITULO I\n\n", texto, flags=re.M)
        texto = _ate(texto, r"^\s*=NOTAS DE TRANSCRIÇÃO=\s*$")
    texto = re.sub(r"^\s*\[Figura[^\]]*\]\s*$", "", texto, flags=re.M)
    texto = re.sub(r"^Produced by.*?pgdp\.net\s*", "", texto, flags=re.M | re.S)
    texto = _ate(texto, r"^Lista de erros corrigidos\s*$")
    texto = re.sub(r"\^\{([^}]{1,3})\}", r"\1", texto)
    # fechos tipográficos que não são obra
    texto = re.sub(r"\n\s*(FIM|FIN)\.?\s*$", "\n", texto.strip())
    texto = re.sub(r"^End of Project Gutenberg.*$", "", texto, flags=re.M)
    return texto.strip()

def texto_guarani():
    """O Guarani em dois tomos vira um livro só: prefácio, as quatro
    partes em sequência e as notas do autor no fim, sem referência
    a página de edição antiga."""
    def tomo(livro_id):
        bruto = open(os.path.join(FONTES, livro_id + ".txt"), encoding="utf-8", errors="replace").read()
        return limpar_bruto(bruto)
    t1, t2 = tomo("67724"), tomo("67725")
    prefacio = _desde(t1, r"^AO LEITOR\s*$")
    prefacio = _ate(prefacio, r"^INDICE\s*$").strip()
    narrativa1 = _desde(t1, r"^PRIMEIRA PARTE\s*\n\s*OS AVENTUREIROS\s*$")
    narrativa1 = _ate(narrativa1, r"^NOTAS\s*$").strip()
    narrativa2 = _desde(t2, r"^TERCEIRA PARTE\s*\n\s*OS AYMORÉS\s*$")
    narrativa2 = _ate(narrativa2, r"^NOTAS\s*$").strip()
    notas = []
    for t in (t1, t2):
        n = _desde(t, r"^NOTAS\s*$")
        n = re.sub(r"^NOTAS\s*\n\s*DO TOMO (PRIMEIRO|SEGUNDO)\s*", "", n, flags=re.M)
        n = _ate(n, r"^FIM DAS NOTAS\b")
        n = re.sub(r"PAG\.\s*\d+\.--", "", n)
        n = re.sub(r"=([^=]{2,60})=\.", r"\1.", n)
        notas.append(n.strip())
    return (prefacio + "\n\n" + narrativa1 + "\n\n" + narrativa2 +
            "\n\nNOTAS DO AUTOR\n\n" + "\n\n".join(notas))


ROMANO = re.compile(r"^(M{0,3})(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")
def eh_cabecalho(linhas, junto):
    if len(linhas) > 2 or len(junto) > 80 or len(junto) < 1: return False
    if re.match(r"^(cap[ií]tulo|parte|livro|canto|pr[oó]logo|ep[ií]logo|introdu[cç][aã]o|pref[aá]cio|conclus[aã]o)\b", junto, re.I): return True
    if ROMANO.match(junto.replace(".","").strip()) and len(junto) <= 8: return True
    if junto == junto.upper() and re.search(r"[A-ZÀ-Ú]", junto) and len(junto) >= 3 and not junto.endswith((".",",",";",":")): return True
    return False

def blocos(texto, verso=False):
    saida = []
    for bloco in re.split(r"\n\s*\n", texto):
        linhas = [l.strip() for l in bloco.split("\n") if l.strip()]
        if not linhas: continue
        junto = " ".join(linhas)
        junto = re.sub(r"\s+"," ",junto).strip()
        if eh_cabecalho(linhas, junto):
            saida.append(("titulo", junto))
        elif verso:
            saida.append(("verso", linhas))
        else:
            # hifenização de fim de linha
            junto = re.sub(r"(\w)- (\w)", r"\1\2", junto)
            saida.append(("paragrafo", junto))
    return saida

def capitulos(bl):
    caps, atual = [], {"titulo":"Início","blocos":[]}
    for tipo, conteudo in bl:
        if tipo == "titulo" and conteudo == atual["titulo"] and not atual["blocos"]:
            continue
        if tipo == "titulo" and (atual["blocos"] or caps):
            caps.append(atual); atual = {"titulo":conteudo,"blocos":[]}
        elif tipo == "titulo" and not atual["blocos"]:
            atual["titulo"] = conteudo
        else:
            atual["blocos"].append((tipo,conteudo))
    caps.append(atual)
    # funde capítulos vazios/curtos demais no seguinte (front matter)
    limpos = []
    for c in caps:
        if not c["blocos"] and limpos:
            limpos[-1]["blocos"].append(("titulo",c["titulo"]))
        elif not c["blocos"]:
            continue
        else:
            limpos.append(c)
    return limpos or caps

# ---------- capa ----------
def fonte(tam, bold=True):
    caminhos = ["/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf",
                "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"] if bold else \
               ["/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    for c in caminhos:
        if os.path.exists(c): return ImageFont.truetype(c, tam)
    return ImageFont.load_default()

def capa(livro, caminho):
    import capas as capas_v2
    return capas_v2.gerar(livro[1], livro[2], livro[3], livro[4], caminho)
def capa_antiga(livro, caminho):
    slug,titulo,autor,ano,bg,ac,motivo = livro[1],livro[2],livro[3],livro[4],livro[6],livro[7],livro[8]
    W,H = 1600,2400
    img = Image.new("RGB",(W,H),bg); d = ImageDraw.Draw(img,"RGBA")
    # textura: linhas finas
    for x in range(0,W,46):
        d.line([(x,0),(x,H)], fill=(255,255,255,7), width=1)
    # motivo
    cx,cy = W//2, 780
    if motivo=="olhos":
        for dx in (-260,260):
            d.ellipse([cx+dx-210,cy-110,cx+dx+210,cy+110], outline=ac+(255,), width=10)
            d.ellipse([cx+dx-70,cy-70,cx+dx+70,cy+70], fill=ac+(255,))
    elif motivo=="espiral":
        for r in range(420,40,-42):
            d.arc([cx-r,cy-r,cx+r,cy+r], start=r, end=r+300, fill=ac+(200,), width=9)
    elif motivo=="circulos":
        for r in (430,320,215,115):
            d.ellipse([cx-r,cy-r,cx+r,cy+r], outline=ac+(210,), width=8)
        d.ellipse([cx-34,cy-34,cx+34,cy+34], fill=ac+(255,))
    elif motivo=="arcos":
        for i,r in enumerate(range(480,120,-90)):
            d.arc([cx-r,cy-r+160,cx+r,cy+r+160], start=180, end=360, fill=ac+(220-i*25,), width=11)
        d.line([(cx-480,cy+160),(cx+480,cy+160)], fill=ac+(255,), width=6)
    elif motivo=="ondas":
        import math
        for k in range(6):
            pts=[(x, cy-260+k*100+int(46*math.sin(x/150+k))) for x in range(140,W-140,12)]
            d.line(pts, fill=ac+(235-k*28,), width=10)
    elif motivo=="folhas":
        for i in range(9):
            x=240+i*140; y=cy+((i%3)-1)*130
            d.ellipse([x-58,y-150,x+58,y+150], outline=ac+(220,), width=8)
            d.line([(x,y-150),(x,y+150)], fill=ac+(220,), width=5)
    elif motivo=="serras":
        pts=[(120,cy+330),(420,cy-80),(650,cy+180),(900,cy-300),(1160,cy+90),(1480,cy+330)]
        d.line(pts, fill=ac+(255,), width=13, joint="curve")
        d.ellipse([cx+300,cy-430,cx+470,cy-260], outline=ac+(255,), width=9)
    # moldura
    d.rectangle([64,64,W-64,H-64], outline=ac+(255,), width=4)
    d.rectangle([88,88,W-88,H-88], outline=ac+(120,), width=2)
    # autor topo
    f_autor = fonte(58, False)
    d.text((W//2,210), autor.upper(), font=f_autor, fill=(240,235,225), anchor="mm")
    d.line([(W//2-90,290),(W//2+90,290)], fill=ac+(255,), width=5)
    # título
    tam = 150 if len(titulo)<=16 else 118 if len(titulo)<=28 else 94
    f_tit = fonte(tam, True)
    linhas = textwrap.wrap(titulo, width=14 if tam>110 else 17)
    y = 1330
    for linha in linhas:
        d.text((W//2,y), linha, font=f_tit, fill=(248,244,236), anchor="mm"); y += int(tam*1.22)
    # rodapé
    f_rod = fonte(46, False)
    d.text((W//2,H-300), "Edição modernizada", font=f_rod, fill=ac, anchor="mm")
    d.text((W//2,H-215), "UNLIBRARY", font=fonte(54,True), fill=(240,235,225), anchor="mm")
    if ano:
        d.text((W//2,H-140), str(ano), font=f_rod, fill=(200,195,185), anchor="mm")
    img.save(caminho, quality=94)
    return caminho

# ---------- EPUB ----------
def gerar_epub(livro, caps, capa_jpg, destino):
    slug,titulo,autor,ano = livro[1],livro[2],livro[3],livro[4]
    uid = f"urn:unlibrary:{slug}-modernizada"
    css = """body{font-family:Georgia,serif;line-height:1.65;margin:5%;color:#1c1a17}
h1{font-size:1.7em;line-height:1.25;margin:1.2em 0 .8em}
p{text-align:justify;margin:0 0 .9em;text-indent:1.4em}
p.sem{text-indent:0}.verso p{text-indent:0;margin:0 0 .15em;text-align:left}
.estrofe{margin:0 0 1.2em}.capa{text-align:center}.capa img{max-width:100%}
.nota{font-style:italic;color:#555}"""
    itens, spine, nav = [], [], []
    arquivos = {}
    arquivos["style.css"] = css
    arquivos["capa.jpg"] = open(capa_jpg,"rb").read()
    arquivos["capa.xhtml"] = f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml"><head><title>{html.escape(titulo)}</title><link rel="stylesheet" href="style.css"/></head>
<body><div class="capa"><img src="capa.jpg" alt="Capa de {html.escape(titulo)}"/></div>
<p class="nota">Edição modernizada para o português brasileiro de 2026: ortografia atual e vocabulário arcaico atualizado, sem reescrever a obra. </p></body></html>'''
    itens.append('<item id="capa" href="capa.xhtml" media-type="application/xhtml+xml"/>')
    itens.append('<item id="capa-img" href="capa.jpg" media-type="image/jpeg" properties="cover-image"/>')
    itens.append('<item id="css" href="style.css" media-type="text/css"/>')
    spine.append('<itemref idref="capa"/>')
    for i,c in enumerate(caps,1):
        nome = f"cap{i:03d}.xhtml"
        corpo = [f"<h1>{html.escape(c['titulo'])}</h1>"]
        for tipo,conteudo in c["blocos"]:
            if tipo=="titulo" and conteudo != c["titulo"]: corpo.append(f"<h2>{html.escape(conteudo)}</h2>")
            elif tipo=="verso":
                corpo.append('<div class="estrofe">'+"".join(f"<p>{html.escape(l)}</p>" for l in conteudo)+"</div>")
            else:
                corpo.append(f"<p>{html.escape(conteudo)}</p>")
        arquivos[nome] = f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml"><head><title>{html.escape(c['titulo'])}</title><link rel="stylesheet" href="style.css"/></head>
<body>{''.join(corpo)}</body></html>'''
        itens.append(f'<item id="cap{i}" href="{nome}" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="cap{i}"/>')
        nav.append(f'<li><a href="{nome}">{html.escape(c["titulo"])}</a></li>')
    arquivos["nav.xhtml"] = f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Sumário</title></head>
<body><nav epub:type="toc"><h1>Sumário</h1><ol>{''.join(nav)}</ol></nav></body></html>'''
    itens.append('<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>')
    opf = f'''<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">{uid}</dc:identifier>
<dc:title>{html.escape(titulo)} — edição modernizada</dc:title>
<dc:creator>{html.escape(autor)}</dc:creator>
<dc:language>pt-BR</dc:language>
<dc:publisher>UnLibrary</dc:publisher>
<meta property="dcterms:modified">2026-12-20T00:00:00Z</meta>
</metadata>
<manifest>{''.join(itens)}</manifest>
<spine>{''.join(spine)}</spine>
</package>'''
    container = '''<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'''
    with zipfile.ZipFile(destino,"w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        for nome,conteudo in arquivos.items():
            z.writestr("OEBPS/"+nome, conteudo, compress_type=zipfile.ZIP_DEFLATED)

# ---------- PDF ----------
def winansi(t):
    trocas={"—":"-","–":"-","“":'"',"”":'"',"‘":"'","’":"'","…":"...","«":'"',"»":'"',"•":"-","\u00a0":" "}
    return "".join(trocas.get(ch,ch) if ord(ch)<=255 else "" for ch in t)
def esc(t): return winansi(t).replace("\\","\\\\").replace("(","\\(").replace(")","\\)")

def gerar_pdf(livro, caps, capa_jpg, destino):
    titulo,autor = livro[2],livro[3]
    W,H,M = 595,842,72
    # layout do corpo: lista de páginas (linhas: fonte,tam,x,y,texto)
    paginas=[]; pagina=[]; y=H-M; cap_pagina={}
    def fecha():
        nonlocal pagina,y
        paginas.append(pagina); pagina=[]; y=H-M
    for ci,c in enumerate(caps):
        if pagina: fecha()
        cap_pagina[ci]=len(paginas)+1  # 1-based dentro do corpo
        for linha in textwrap.wrap(c["titulo"],34):
            pagina.append(("F1",19,M,y,linha)); y-=26
        y-=14
        for tipo,conteudo in c["blocos"]:
            if tipo=="titulo" and conteudo != c["titulo"]:
                if y<150: fecha()
                y-=10
                for linha in textwrap.wrap(conteudo,40):
                    pagina.append(("F1",15,M,y,linha)); y-=21
                y-=6
            elif tipo=="verso":
                for l in conteudo:
                    if y<84: fecha()
                    pagina.append(("F3",11.5,M+36,y,l)); y-=16
                y-=10
            else:
                for linha in textwrap.wrap(conteudo,88):
                    if y<84: fecha()
                    pagina.append(("F3",11.5,M,y,linha)); y-=16.5
                y-=8
    if pagina: fecha()
    # sumário
    toc_linhas=[c["titulo"] for c in caps]
    toc_paginas=max(1,(len(toc_linhas)+38)//39)
    offset=1+toc_paginas  # capa + sumário antes do corpo
    objetos=[]
    def add(c):
        objetos.append(c if isinstance(c,bytes) else c.encode("latin-1","replace")); return len(objetos)
    f1=add("<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold /Encoding /WinAnsiEncoding >>")
    f2=add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    f3=add("<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >>")
    img=open(capa_jpg,"rb").read()
    im=Image.open(capa_jpg)
    img_id=add(b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length %d >>\nstream\n"%(im.width,im.height,len(img))+img+b"\nendstream")
    paginas_id=add("")
    ids=[]
    def nova_pagina(conteudo):
        cid=add("<< /Length %d >>\nstream\n%s\nendstream"%(len(conteudo.encode('latin-1','replace')),conteudo))
        pid=add("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %d %d] /Resources << /Font << /F1 %d 0 R /F2 %d 0 R /F3 %d 0 R >> /XObject << /Capa %d 0 R >> >> /Contents %d 0 R >>"%(paginas_id,W,H,f1,f2,f3,img_id,cid))
        ids.append(pid); return pid
    # capa página inteira
    nova_pagina("q %d 0 0 %d 0 0 cm /Capa Do Q"%(W,H))
    # sumário
    for p in range(toc_paginas):
        linhas=[("F1",20,M,H-M,"Sumário")]
        yy=H-M-44
        for i in range(p*39,min((p+1)*39,len(toc_linhas))):
            t=toc_linhas[i][:62]
            linhas.append(("F3",11.5,M,yy,t))
            yy-=19
        conteudo="\n".join("BT /%s %s Tf 0.12 0.12 0.10 rg %s %s Td (%s) Tj ET"%(f,tam,x,yy2,esc(tx)) for f,tam,x,yy2,tx in linhas)
        nova_pagina(conteudo)
    # corpo
    for n,pagina in enumerate(paginas,1):
        linhas=list(pagina)
        conteudo="\n".join("BT /%s %s Tf 0.13 0.13 0.11 rg %s %s Td (%s) Tj ET"%(f,tam,x,yy,esc(tx)) for f,tam,x,yy,tx in linhas)
        nova_pagina(conteudo)
    objetos[paginas_id-1]=("<< /Type /Pages /Kids [%s] /Count %d >>"%(" ".join(f"{i} 0 R" for i in ids),len(ids))).encode()
    catalogo=add("<< /Type /Catalog /Pages %d 0 R /Lang (pt-BR) >>"%paginas_id)
    info=add("<< /Title (%s) /Author (%s) /Subject (%s) /Creator (UnLibrary) /Producer (UnLibrary) >>"%(esc(titulo+" - "+autor+" - UnLibrary"),esc(autor),esc("Edição UnLibrary com a ortografia atual")))
    saida=bytearray(b"%PDF-1.4\n"); offsets=[]
    for i,obj in enumerate(objetos,1):
        offsets.append(len(saida))
        saida+=b"%d 0 obj\n"%i+obj+b"\nendobj\n"
    xref=len(saida)
    saida+=b"xref\n0 %d\n0000000000 65535 f \n"%(len(objetos)+1)
    for o in offsets: saida+=b"%010d 00000 n \n"%o
    saida+=b"trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF"%(len(objetos)+1,catalogo,info,xref)
    # Root precisa ser Catalog: corrige usando objeto extra
    # (reconstrói trailer apontando pra catalog criado antes do xref não é possível aqui;
    #  então paginas_id vira catalog+pages combinados abaixo)
    open(destino,"wb").write(saida)
    return len(ids)

def corrigir_catalog(destino):
    """Garante /Type /Catalog: reescreve o objeto Pages como Catalog+Pages não é válido;
    em vez disso injeta Catalog como novo objeto e refaz xref via leitura simples."""
    dados=open(destino,"rb").read()
    # acha objeto Pages
    m=re.search(rb"(\d+) 0 obj\n<< /Type /Pages",dados)
    pages_id=int(m.group(1))
    # novo objeto catalog antes do xref
    maxid=max(int(x) for x in re.findall(rb"(?m)^(\d+) 0 obj",dados))
    catalog_id=maxid+1
    corpo=dados[:dados.index(b"xref")]
    corpo+=b"%d 0 obj\n<< /Type /Catalog /Pages %d 0 R >>\nendobj\n"%(catalog_id,pages_id)
    offsets={}
    for mm in re.finditer(rb"(?m)^(\d+) 0 obj",corpo):
        offsets[int(mm.group(1))]=mm.start()
    xref=len(corpo); n=catalog_id+1
    corpo+=b"xref\n0 %d\n0000000000 65535 f \n"%n
    for i in range(1,n):
        corpo+=b"%010d 00000 n \n"%offsets[i]
    # Info: mantém o último objeto antes do catalog
    corpo+=b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF"%(n,catalog_id,xref)
    open(destino,"wb").write(corpo)

def carregar_dicionario(caminho):
    d={}
    try:
        for linha in open(caminho,encoding="utf-8"):
            linha=linha.strip()
            if not linha or linha.startswith("#") or ":" not in linha: continue
            a,b=linha.split(":",1); a,b=a.strip().lower(),b.strip()
            if a and b and a!=b.lower() and " " not in a:
                d[a]=b
    except FileNotFoundError:
        pass
    return d

def processar(livro, extra_palavras=None):
    if livro[0] in ("40409","18220","42942","31347","67740","67724","44540","31971","17515"):
        PALAVRAS.update(carregar_dicionario(os.path.join(BASE,"..","modernizacao-eca-alencar.txt")))
    if livro[0] in ("55752","54829","55682","57001","33056","67162","67780"):
        PALAVRAS.update(carregar_dicionario(os.path.join(BASE,"..","modernizacao-machado.txt")))
    if extra_palavras:
        PALAVRAS.update({k.lower():v for k,v in extra_palavras.items() if k.lower()!=v.lower()})
    if livro[0] == "67724":
        texto = texto_guarani()
    else:
        bruto=open(os.path.join(FONTES,livro[0]+".txt"),encoding="utf-8",errors="replace").read()
        texto=preparar_texto(livro[0], limpar_bruto(bruto))
    texto=modernizar_verso(texto) if livro[5] else modernizar(texto)
    bl=blocos(texto, verso=livro[5])
    caps=capitulos(bl)
    capa_jpg=os.path.join(SAIDA,livro[1]+"-capa.jpg")
    capa(livro,capa_jpg)
    epub=os.path.join(SAIDA,livro[1]+"-modernizado.epub")
    pdf=os.path.join(SAIDA,livro[1]+"-modernizado.pdf")
    gerar_epub(livro,caps,capa_jpg,epub)
    npag=gerar_pdf(livro,caps,capa_jpg,pdf)
    corrigir_catalog(pdf)
    palavras=sum(len(str(c).split()) for cap in caps for _,c in cap["blocos"])
    return {"slug":livro[1],"titulo":livro[2],"capitulos":len(caps),"palavras":palavras,
            "paginas_pdf":npag,"epub_kb":os.path.getsize(epub)//1024,"pdf_kb":os.path.getsize(pdf)//1024}

if __name__=="__main__":
    import sys
    alvos=[l for l in LIVROS if not sys.argv[1:] or l[1] in sys.argv[1:]]
    for livro in alvos:
        print(processar(livro), flush=True)
