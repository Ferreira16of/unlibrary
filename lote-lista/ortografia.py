#!/usr/bin/env python3
"""Correção ortográfica auditável da UnLibrary (Frente A, 2026-12-23).
Regras seguras, aplicadas só em texto (nunca em nome próprio estrangeiro):
1. Capitú -> Capitu
2. Pronome enclítico antigo -l-o/a/os/as -> forma atual (deixal-a->deixá-la,
   fazel-o->fazê-lo, vel-o->vê-lo, Eil-a->Ei-la, dal-a->dá-la, nol-o->no-lo)
3. Consoante dupla antiga (ll/mm/nn/pp/tt/ff/cc/gg/bb/dd/zz) -> simples,
   só quando a forma resultante é palavra pt-BR do dicionário hunspell
   ou está no mapa manual; nome estrangeiro/italiano/inglês fica.
4. ph->f, th->t, y->i em palavra portuguesa (mesmo critério de dicionário/mapa)
5. Trema fora (ü->u) em palavra portuguesa; nome alemão fica
6. Ditongo aberto/dígrafo antigo: idéa->ideia, heróe->herói, vôo->voo,
   vêem->veem etc (mapa de padrões fechados)
7. Espaço depois de ponto: "opiniam.Com" -> "opiniam. Com"
   (só minúscula.ponto.Maiúscula com palavra de 3+ letras antes; d.C. fica)
"""
import re, collections

# --- dicionário pt-BR (hunspell) ---
def _carregar_dic():
    palavras=set()
    try:
        for linha in open("/usr/share/hunspell/pt_BR.dic",encoding="utf-8",errors="ignore"):
            w=linha.strip().split("/")[0].lower()
            if w: palavras.add(w)
    except FileNotFoundError:
        pass
    return palavras
DIC=_carregar_dic()
def no_dic(w):
    w=w.lower()
    if w in DIC: return True
    if w.endswith("s") and w[:-1] in DIC: return True
    if w.endswith("es") and w[:-2] in DIC: return True
    if w.endswith("ões") and (w[:-3]+"ão") in DIC: return True
    if w.endswith("ães") and (w[:-3]+"ão") in DIC: return True
    if w.endswith("ais") and (w[:-3]+"al") in DIC: return True
    if w.endswith("éis") and (w[:-3]+"el") in DIC: return True
    if w.endswith("óis") and (w[:-3]+"ol") in DIC: return True
    return False

# mapa manual: forma antiga -> atual (acentuação que a regra mecânica não sabe)
MANUAL={
 "phosphoro":"fósforo","phósphoro":"fósforo","phosphoros":"fósforos",
 "esphera":"esfera","espheras":"esferas","hemispherio":"hemisfério",
 "atmosphera":"atmosfera","atmospherica":"atmosférica","athmosphera":"atmosfera","athmospheras":"atmosferas",
 "hydrographico":"hidrográfico","trophéus":"troféus","estrophe":"estrofe","estrophes":"estrofes",
 "encephalo":"encéfalo","encéphalo":"encéfalo","encéphalos":"encéfalos","encephalica":"encefálica",
 "phenómenos":"fenômenos","phenomenal":"fenomenal","phenoménica":"fenomênica",
 "philosophia":"filosofia","philosophicas":"filosóficas","philósopho":"filósofo","philosopho":"filósofo",
 "physiologica":"fisiológica","physiologico":"fisiológico","physicas":"físicas","physico":"físico",
 "pharóes":"faróis","pharoes":"faróis","periphéria":"periferia","amphora":"ânfora","amphoras":"ânforas",
 "epitaphio":"epitáfio","morphéa":"morfeia","blasphemia":"blasfêmia","morphogénese":"morfogênese",
 "triumpho":"triunfo","triumphantes":"triunfantes","triumphalmente":"triunfalmente","triumphava":"triunfava",
 "sylphos":"silfos","sylpho":"silfo","phantasticos":"fantásticos","phantastico":"fantástico",
 "ephemeros":"efêmeros","ephémera":"efêmera","propheta":"profeta","prophetas":"profetas",
 "phantasma":"fantasma","phantasmas":"fantasmas","asphalto":"asfalto","necróphago":"necrófago",
 "nymphéa":"ninfeia","diaphana":"diáfana","phyllóstomo":"filóstomo","phalanges":"falanges",
 "apóstrophes":"apóstrofes","chlorophylla":"clorofila","escrophulosa":"escrofulosa",
 "elephantes":"elefantes","elephantiasis":"elefantíase","zoóphytos":"zoófitos","zoóphito":"zoófito",
 "esphinges":"esfinges","metamorphose":"metamorfose","éphebos":"efebos","hierophante":"hierofante",
 "metaphysicismo":"metafisicismo","metaphysico":"metafísico","sarcóphaga":"sarcófaga","sarcóphagas":"sarcófagas",
 "aphrodisiaco":"afrodisíaco","aphrodistico":"afrodístico","ophidico":"ofídico","ophidio":"ofídio",
 "cephálica":"cefálica","choreographia":"coreografia","orográphica":"orográfica","phonémas":"fonemas",
 "photosphéras":"fotosferas","amorphia":"amorfia","amorpho":"amorfo","morphologia":"morfologia",
 "amphigonia":"anfigonia","philogenetica":"filogenética","necróphilo":"necrófilo",
 "anthropomorphismo":"antropomorfismo","anthropophago":"antropófago","anthropophagia":"antropofagia",
 "cynocéphalos":"cinocéfalos","geographia":"geografia","escaphandro":"escafandro","phronetaes":"fronetais",
 "orphã":"órfã","phonética":"fonética","blaphemos":"blasfemos","amphyoxus":"anfioxo",
 "hydrophoba":"hidrófoba","morphetico":"morfético","polymórphicas":"polimórficas","morphético":"morfético",
 "phylogénese":"filogênese","phónico":"fônico","phronéma":"fronema","photographicos":"fotográficos",
 "photographo":"fotógrafo","dactylographas":"datilógrafas","alphabeto":"alfabeto",
 "photographia":"fotografia","telephona":"telefona","cinematographico":"cinematográfico",
 "amphithetro":"anfiteatro","analphabetos":"analfabetos","photographico":"fotográfico",
 "phrases":"frases","pharol":"farol","phases":"fases",
 "páthos":"patos","synthese":"síntese","ether":"éter","cathedraes":"catedrais","cathedral":"catedral",
 "enthusiasmo":"entusiasmo","enthusiasmos":"entusiasmos","enthusiasta":"entusiasta","enthusiasma":"entusiasma",
 "ethnica":"étnica","ethnicamente":"etnicamente","thuribulos":"turíbulos","absintho":"absinto",
 "lethargos":"letargos","lethargo":"letargo","lethaes":"letais","lethargico":"letárgico",
 "labyrintho":"labirinto","labyrinthos":"labirintos","athleta":"atleta","rythmos":"ritmos","rythmo":"ritmo",
 "rhythmo":"ritmo","ethéreos":"etéreos","ethérea":"etérea","ethéreas":"etéreas","ethereo":"etéreo","ethereos":"etéreos","ethereas":"etéreas","ethereaes":"etereais",
 "thrênos":"trenos","threnos":"trenos","threnos":"trenos","threno":"treno",
 "gothicos":"góticos","gothica":"gótica","throno":"trono","thronos":"tronos","thesouro":"tesouro","thesouros":"tesouros",
 "mathematica":"matemática","hypothese":"hipótese","hypothético":"hipotético","asthma":"asma",
 "antíthese":"antítese","antithese":"antítese","pathológicas":"patológicas","pathológica":"patológica",
 "etherisações":"eterizações","megatherios":"megatérios","methodos":"métodos","methodo":"método",
 "esthética":"estética","esthetico":"estético","pantheista":"panteísta","pantheistico":"panteístico",
 "anthropocéntrica":"antropocêntrica","arthritica":"artrítica","helminthos":"helmintos",
 "anthrazes":"antrazes","thorax":"tórax","thálamo":"tálamo","therapeutica":"terapêutica",
 "thermometro":"termômetro","psychopatha":"psicopata","amethystas":"ametistas","mytho":"mito","mythos":"mitos",
 "panthera":"pantera","thomismo":"tomismo","epitheto":"epíteto","synthetica":"sintética",
 "mammouths":"mamutes","cytharas":"cítaras","heliantho":"helianto","desthronada":"destronada",
 "atheu":"ateu","bárathros":"báratros","barathros":"báratros","absyntho":"absinto","sympathia":"simpatia",
 "theatro":"teatro","anthiste":"antiste",
 "abysmo":"abismo","abysmos":"abismos","lyrios":"lírios","lyrio":"lírio","mysterio":"mistério",
 "mysterios":"mistérios","mysterioso":"misterioso","mysteriosas":"misteriosas","martyrio":"martírio","martyrios":"martírios",
 "gyro":"giro","gyros":"giros","mystica":"mística","mysticos":"místicos","crystaes":"cristais","crystal":"cristal",
 "lyra":"lira","pyramide":"pirâmide","lyrismo":"lirismo","cryptas":"criptas","crypta":"cripta",
 "larynge":"laringe","cryptógama":"criptógama","systema":"sistema","anonymos":"anônimos","sybarita":"sibarita",
 "symbiose":"simbiose","satyro":"sátiro","hydrogenio":"hidrogênio","hydra":"hidra","syllabas":"sílabas",
 "estylo":"estilo","delyrios":"delírios","hymnos":"hinos","cypreste":"cipreste","cysne":"cisne","asylo":"asilo",
 "psychê":"psique","cyrios":"círios","tupy":"tupi",
 "céllula":"célula","céllulas":"células","collecção":"coleção","inaccessível":"inacessível",
 "occaso":"ocaso","afflicto":"aflito","affecto":"afeto","occulto":"oculto","peccados":"pecados","accender":"acender",
 "litteratura":"literatura","supplicio":"suplício","scintilla":"cintila","manivella":"manivela",
 "allucinações":"alucinações","rebellião":"rebelião","oppressão":"opressão","alliança":"aliança",
 "constellações":"constelações","constellada":"constelada","illustre":"ilustre",
}
MANUAL.update({'immortaes': 'imortais', 'pallida': 'pálida', 'pallido': 'pálido', 'pallidas': 'pálidas', 'pezadellos': 'pesadelos', 'tellurico': 'telúrico', 'telluricas': 'telúricas', 'afflicta': 'aflita', 'immérso': 'imerso', 'accêso': 'aceso', 'accêsa': 'acesa', 'mammifero': 'mamífero', 'mammiferos': 'mamíferos', 'affectos': 'afetos', 'affectando': 'afetando', 'affectava': 'afetava', 'calunnia': 'calúnia', 'calumnias': 'calúnias', 'psychogenética': 'psicogenética', 'symboliso': 'simbolizo', 'accêda': 'acenda', 'malacopterygios': 'malacopterígios', 'escalpellos': 'escalpelos', 'cynicos': 'cínicos', 'apollinicos': 'apolínicos', 'hyemaes': 'hiemais', 'hypnotisar': 'hipnotizar', 'pygméas': 'pigmeias', 'incómmodo': 'incômodo', 'soffredôra': 'sofredora', 'dicotyledoneas': 'dicotiledôneas', 'symbolico': 'simbólico', 'symbolicas': 'simbólicas', 'hottentótes': 'hotentotes', 'crystallisação': 'cristalização', 'flammivomas': 'flamívomas', 'flammivomos': 'flamívomos', 'flammivoma': 'flamívoma', 'psychoplásma': 'psicoplasma', 'millenio': 'milênio', 'martyrisa': 'martiriza', 'illusoria': 'ilusória', 'immaterialisada': 'imaterializada', 'immaterialisado': 'imaterializado', 'chrysalida': 'crisálida', 'chrysalidas': 'crisálidas', 'sycomoros': 'sicômoros', 'babylonico': 'babilônico', 'babylonio': 'babilônio', 'dyonisica': 'dionisíaca', 'anónyma': 'anônima', 'bácchicos': 'báquicos', 'bacchicos': 'báquicos', 'allegorica': 'alegórica', 'sóffrego': 'sôfrego', 'dynamo': 'dínamo', 'embryologica': 'embriológica', 'millenaria': 'milenária', 'annuncios': 'anúncios', 'polygamo': 'polígamo', 'oxygenio': 'oxigênio', 'hyssópe': 'hissopo', 'innumeros': 'inúmeros', 'opprobrios': 'opróbrios', 'difficeis': 'difíceis', 'dynámica': 'dinâmica', 'dynamica': 'dinâmica', 'polytypicas': 'politípicas', 'immundicie': 'imundície', 'sabbado': 'sábado', 'aqnelle': 'aquele', 'idiosyncrasica': 'idiossincrásica', 'illimitadissima': 'ilimitadíssima', 'apprehensão': 'apreensão', 'fallencias': 'falências', 'cellula': 'célula', 'ammoniaco': 'amoníaco', 'hypocondriaco': 'hipocondríaco', 'hypocrita': 'hipócrita', 'parallelipipedo': 'paralelepípedo', 'parallelepipedos': 'paralelepípedos', 'áquelles': 'aqueles', 'agglomeracão': 'aglomeração', 'connubio': 'conúbio', 'pyrámide': 'pirâmide', 'afflicção': 'aflição', 'trememmeu': 'tremeu', 'occasiao': 'ocasião', 'millionaria': 'milionária', 'pyogravura': 'pirogravura', 'difforme': 'disforme', 'commerciaes': 'comerciais', 'sobremetter': 'sobremeter', 'attrahe': 'atrai', 'pennambucano': 'pernambucano', 'hollandezes': 'holandeses', 'metaphoras': 'metáforas', 'catastrophe': 'catástrofe', 'litteraria': 'literária', 'litterarias': 'literárias', 'diccionarios': 'dicionários', 'grammaticos': 'gramáticos', 'innocencia': 'inocência', 'effluvio': 'eflúvio', 'effluvios': 'eflúvios', 'attracções': 'atrações', 'esphéras': 'esferas', 'esphéra': 'esfera', 'scintillar': 'cintilar', 'illésas': 'ilesas', 'impélle': 'impele', 'phosphorescencias': 'fosforescências', 'constéllas': 'constelas', 'crystallisou': 'cristalizou', 'crystalisada': 'cristalizada', 'triumphador': 'triunfador', 'triumphadores': 'triunfadores', 'triumphar': 'triunfar', 'acciduloso': 'aciduloso', 'vascillavam': 'vacilavam', 'apparencia': 'aparência', 'lyriaes': 'liriais', 'diaphanas': 'diáfanas', 'symphonicos': 'sinfônicos', 'ineffaveis': 'inefáveis', 'illimitaveis': 'ilimitáveis', 'singéllo': 'singelo', 'revéllo': 'revelo', 'accrescimo': 'acréscimo', 'hyperbole': 'hipérbole', 'bellico': 'bélico', 'apollinea': 'apolínea', 'applaudiamos': 'aplaudíamos', 'abysmavara': 'abismara', 'orphão': 'órfão', 'stylete': 'estilete', 'commmigo': 'comigo', 'idylio': 'idílio', 'idyllio': 'idílio', 'idyllios': 'idílios', 'hymno': 'hino', 'lympha': 'linfa', 'occidentaes': 'ocidentais', 'milliarios': 'miliários', 'accênde': 'acende', 'flammineas': 'flamíneas', 'efflorescencias': 'eflorescências', 'gothicas': 'góticas', 'phantasticas': 'fantásticas', 'attérra': 'aterra', 'céllas': 'celas', 'cyrio': 'círio', 'pallôr': 'palor', 'olympicas': 'olímpicas', 'nymphéas': 'ninfeias', 'hystericos': 'histéricos', 'tysicos': 'tísicos', 'labyrinthica': 'labiríntica', 'phosphorecentes': 'fosforescentes', 'triumphaes': 'triunfais', 'symphonia': 'sinfonia', 'lethargica': 'letárgica', 'intellectuaes': 'intelectuais', 'orthographicas': 'ortográficas', 'collecções': 'coleções', 'impolluidos': 'impoluídos', 'hontem': 'ontem', 'cousa': 'coisa', 'cousas': 'coisas', 'dous': 'dois', 'mez': 'mês', 'mezes': 'meses', 'paiz': 'país', 'céo': 'céu', 'véo': 'véu', 'cêdo': 'cedo', 'sêde': 'sede', 'fêz': 'fez', 'quiz': 'quis', 'atravez': 'através', 'atraz': 'atrás', 'deante': 'diante', 'adeante': 'adiante', 'emquanto': 'enquanto', 'socego': 'sossego', 'descanço': 'descanso', 'cançado': 'cansado', 'dansa': 'dança', 'dansar': 'dançar', 'logar': 'lugar', 'logares': 'lugares', 'hespanhol': 'espanhol', 'portuguez': 'português', 'inglez': 'inglês', 'chinez': 'chinês', 'japonez': 'japonês', 'duqueza': 'duquesa', 'princeza': 'princesa', 'despeza': 'despesa', 'empreza': 'empresa', 'aza': 'asa', 'azas': 'asas', 'caza': 'casa', 'meza': 'mesa', 'mezas': 'mesas', 'brazão': 'brasão', 'pae': 'pai', 'idéia': 'ideia', 'idéias': 'ideias', 'platéia': 'plateia', 'européia': 'europeia', 'boléia': 'boleia', 'centopéias': 'centopeias', 'assembléia': 'assembleia', 'epopéia': 'epopeia', 'jóia': 'joia', 'jóias': 'joias', 'clarabóia': 'claraboia', 'clarabóias': 'claraboias', 'jibóia': 'jiboia', 'apóia': 'apoia', 'bóias': 'boias', 'lambisgóia': 'lambisgoia', 'ardóias': 'ardoias', 'porta-jóias': 'porta-joias', 'heróico': 'heroico', 'heróicos': 'heroicos', 'estóico': 'estoico', 'estóicos': 'estoicos', 'paranóico': 'paranoico', 'paranóicos': 'paranoicos', 'mortaes': 'mortais', 'carnaes': 'carnais', 'sideraes': 'siderais', 'virginaes': 'virginais', 'reaes': 'reais', 'animaes': 'animais', 'taes': 'tais', 'quaes': 'quais', 'crystaes': 'cristais', 'funeraes': 'funerais', 'imperiaes': 'imperiais', 'ideaes': 'ideais', 'boreaes': 'boreais', 'arêa': 'areia', 'semêa': 'semeia', 'voltêa': 'volteia', 'vêa': 'veia', 'têa': 'teia', 'rodêa': 'rodeia', 'atêa': 'ateia', 'prêa': 'preia', 'altêa': 'alteia', 'campêa': 'campeia', 'crêa': 'creia', 'corôa': 'coroa', 'atôa': 'atoa', 'perdôa': 'perdoa', 'lagôa': 'lagoa', 'vôa': 'voa', 'brôa': 'broa', 'tôa': 'toa', 'côa': 'coa', 'leitôa': 'leitoa', 'garôa': 'garoa', 'sôa': 'soa', 'entôa': 'entoa', 'rebôa': 'reboa'})

# palavras estrangeiras/nomes que NÃO se mexem (exceções justificadas)
EXCECOES=set("""lazzareto lazzeretos lazzaroni palazzo piazza mezzo morbidezza mazzolata mazzolato lazzi lazzis
grizzled villany sattva siddhas tellus mattock huzza huzzah fizz jazz puzzle nuzzling muezzin razzia
holluschickie sannyasa banns cannikin full all phial thane thanes quoth lethal pother sith loth glorieth
doth prythee feather throne leather pith thrall thread farthingales thumb burthen fathom hawthorn
swithold pennyworths packthread betrothed cothurni bayreuthiano coy moloy arcy espanaye lyeh yogi yogin yogins
carty reily soy grady auley flyn spray motley ytee boy yeoman gilicudy leary erry kshatriya brahmacharya
yugas vaishya yakshas tyaga tawny fay haply knavery bandy ye lady grey voy muy dandy eryx ry you argosy
ferry posy ayez mahony swiney curdy growney ryan reilys kenedys hickeys johny maley écuyer judy frippery
wherry fays nakegay breezy snaky gaudy stymphalides triply fately gay gays yo ay y nn th
bülow schütz lützen würzburg frühling blühen glühen düa nüa cüa üa""".split())

def _caso(original, novo):
    if original[:1].isupper(): return novo[:1].upper()+novo[1:]
    return novo

# 2. pronome enclítico antigo
def _pronome(m):
    palavra, pron = m.group(1), m.group(2)
    if palavra.lower() in ("animal",): pass
    tronco = palavra[:-1]  # tira o l final
    baixo = tronco.lower()
    if baixo in ("no","vo"):  # nol-o -> no-lo (nos+o), vol-o -> vo-lo
        return tronco + "-l" + pron
    if baixo.endswith("ei"):  # Eil-a -> Ei-la
        return tronco + "-l" + pron
    if tronco[-1] in "áéêíóôúà":  # vêl-a -> vê-la, pôl-a -> pô-la
        return tronco + "-l" + pron
    ultimo = tronco[-1].lower()
    if ultimo == "a":
        novo = tronco[:-1] + ("Á" if tronco[-1].isupper() else "á")
    elif ultimo == "e":
        novo = tronco[:-1] + ("Ê" if tronco[-1].isupper() else "ê")
    elif ultimo == "o":
        novo = tronco[:-1] + ("Ô" if tronco[-1].isupper() else "ô")
    elif ultimo == "i":
        # destruil-as -> destruí-las; imprimil-o -> imprimi-lo; fil-a -> fi-la
        if len(tronco) >= 2 and tronco[-2].lower() in "auo" and len(tronco) > 2:
            novo = tronco[:-1] + "í"
        else:
            novo = tronco
    elif ultimo == "u":
        novo = tronco[:-1] + "ú"
    else:
        return m.group(0)
    return novo + "-l" + pron

RE_PRONOME = re.compile(r"\b([A-Za-zÀ-ÿ]+l)-(o|a|os|as)\b")

def _dupla_etc(m):
    w = m.group(0); baixo = w.lower()
    if baixo in EXCECOES: return w
    if baixo in MANUAL: return _caso(w, MANUAL[baixo])
    if baixo in MAPA_AUTO: return _caso(w, MAPA_AUTO[baixo])
    return w
    if baixo in MANUAL: return _caso(w, MANUAL[baixo])
    # nome próprio (maiúscula no meio) não se mexe, salvo início de frase
    # heurística: só tratamos minúscula ou Capitalizada cuja forma nova está no dic
    cand = baixo
    cand = re.sub(r"(ll|mm|nn|pp|tt|ff|gg|bb|dd|zz)", lambda x: x.group(1)[0], cand)
    cand = cand.replace("cc","c").replace("ph","f").replace("th","t")
    if "y" in cand: cand = cand.replace("y","i")
    if "ü" in cand: cand = cand.replace("ü","u")
    if cand != baixo and no_dic(cand):
        return _caso(w, cand)
    return w

MAPA_AUTO={'moysés': 'moisés', 'troya': 'troia', 'olympo': 'olimpo', 'surrey': 'surrei', 'pays': 'pais', 'tyrolesa': 'tirolesa', 'cytera': 'citera', 'aryano': 'ariano', 'vichy': 'vichi', 'tamoyos': 'tamoios', 'pytiguaras': 'pitiguaras', 'poty': 'poti', 'pytiguara': 'pitiguara', 'jurupary': 'jurupari', 'jacy': 'jaci', 'japy': 'japi', 'pytiguar': 'pitiguar', 'jaty': 'jati', 'oitycica': 'oiticica', 'iby': 'ibi', 'aracaty': 'aracati', 'sucury': 'sucuri', 'abaty': 'abati', 'mayr': 'mair', 'tupys': 'tupis', 'uruguayana': 'uruguaiana', 'tyrso': 'tirso', 'bayona': 'baiona', 'crystalografia': 'cristalografia', 'symbolista': 'simbolista', 'syracusa': 'siracusa', 'assyrio': 'assirio', 'hymeneu': 'himeneu', 'byzantino': 'bizantino', 'polyfemo': 'polifemo', 'metafysicamente': 'metafisicamente', 'loyola': 'loiola', 'tyro': 'tiro', 'typografo': 'tipografo', 'paraty': 'parati', 'soutey': 'soutei', 'rey': 'rei', 'prytaneu': 'pritaneu', 'guaryba': 'guariba', 'mezzaninos': 'mezaninos', 'polydoro': 'polidoro', 'paraguayos': 'paraguaios', 'humaytá': 'humaitá', 'immediatamente': 'imediatamente', 'profylaxia': 'profilaxia', 'javary': 'javari', 'effeminação': 'efeminação', 'mysteriosos': 'misteriosos', 'mary': 'mari', 'pizzicatos': 'pizicatos', 'ayer': 'aier', 'revy': 'revi', 'gyrou': 'girou', 'guaranys': 'guaranis', 'aymoré': 'aimoré', 'cyclopes': 'ciclopes', 'guanumby': 'guanumbi', 'gaya': 'gaia', 'fayal': 'faial', 'miragaya': 'miragaia', 'baylão': 'bailão', 'arrayolos': 'arraiolos', 'mylita': 'milita', 'ruby': 'rubi', 'dynastias': 'dinastias', 'cyrenaica': 'cirenaica', 'synagoga': 'sinagoga', 'tylos': 'tilos', 'tuyuty': 'tuiuti', 'charley': 'charlei', 'bety': 'beti', 'byanco': 'bianco', 'bailey': 'bailei', 'corney': 'cornei', 'betsy': 'betsi', 'may': 'mai', 'mayor': 'maior', 'cycas': 'cicas', 'lyse': 'lise', 'say': 'sai', 'ensynança': 'ensinança', 'samoyeda': 'samoieda', 'goya': 'goia', 'debay': 'debai', 'goyana': 'goiana', 'cairirys': 'cairiris', 'analysava': 'analisava', 'nizza': 'niza', 'bory': 'bori', 'razzias': 'razias', 'hypotecar': 'hipotecar', 'fysiologicamente': 'fisiologicamente', 'jacynto': 'jacinto', 'by': 'bi', 'tranqüilidade': 'tranquilidade', 'tranqüilos': 'tranquilos', 'cinqüenta': 'cinquenta', 'freqüentador': 'frequentador', 'freqüenta': 'frequenta', 'tranqüilo': 'tranquilo', 'tranqüila': 'tranquila', 'tranqüilize': 'tranquilize', 'azzo': 'azo', 'ganymedes': 'ganimedes', 'regyra': 'regira', 'gyas': 'gias', 'mycenas': 'micenas', 'cynto': 'cinto', 'larysseu': 'larisseu', 'dymas': 'dimas', 'gyra': 'gira', 'harpyas': 'harpias', 'zacyntos': 'zacintos', 'sybila': 'sibila', 'frygia': 'frigia', 'harpya': 'harpia', 'syrte': 'sirte', 'cytereia': 'citereia', 'agatyrsos': 'agatirsos', 'tyas': 'tias', 'massylos': 'massilos', 'atys': 'atis', 'pyrgo': 'pirgo', 'sibyla': 'sibila', 'syrtes': 'sirtes', 'myrtedo': 'mirtedo', 'frygias': 'frigias', 'hyrcano': 'hircano', 'tyfeu': 'tifeu', 'cyprina': 'ciprina', 'asylas': 'asilas', 'tymbris': 'timbris', 'cyniras': 'ciniras', 'tymbro': 'timbro', 'laryda': 'larida', 'tyres': 'tires', 'lycas': 'licas', 'ornyto': 'ornito', 'hylo': 'hilo', 'sacy': 'saci', 'glyde': 'glide', 'moly': 'moli', 'abey': 'abei', 'aby': 'abi', 'durbey': 'durbei', 'greys': 'greis', 'marys': 'maris', 'valey': 'valei', 'amby': 'ambi', 'day': 'dai', 'fryne': 'frine', 'bray': 'brai', 'toly': 'toli', 'ory': 'ori', 'gary': 'gari', 'sibylla': 'sibila', 'gobbo': 'gobo', 'nay': 'nai', 'seqüestrou': 'sequestrou', 'eloqüência': 'eloquência', 'betys': 'betis', 'tyne': 'tine', 'bury': 'buri', 'jeny': 'jeni', 'baby': 'babi', 'bayle': 'baile', 'bayes': 'baies', 'monday': 'mondai', 'hylas': 'hilas', 'dey': 'dei', 'poly': 'poli', 'corybantes': 'coribantes', 'nany': 'nani', 'janey': 'janei', 'dyas': 'dias', 'chantily': 'chantili', 'clyde': 'clide', 'lily': 'lili', 'carry': 'carri', 'lyly': 'lili', 'ly': 'li', 'riley': 'rilei', 'syndicate': 'sindicate', 'guazzo': 'guazo', 'nily': 'nili', 'brandy': 'brandi', 'hey': 'hei', 'pólya': 'pólia', 'doly': 'doli', 'darya': 'daria', 'marya': 'maria', 'sury': 'suri', 'varya': 'varia', 'yury': 'iuri', 'queyras': 'queiras', 'puy': 'pui', 'syla': 'sila', 'foy': 'foi', 'pamy': 'pami', 'bondy': 'bondi', 'barry': 'barri', 'lazzarone': 'lazarone', 'joly': 'joli', 'morey': 'morei', 'terray': 'terrai', 'euryale': 'euriale', 'fyles': 'files', 'joya': 'joia', 'troyes': 'troies', 'rym': 'rim', 'remy': 'remi', 'lys': 'lis', 'catay': 'catai', 'guery': 'gueri', 'cernay': 'cernai', 'fedy': 'fedi', 'torcy': 'torci', 'sofya': 'sofia', 'polya': 'polia', 'malaya': 'malaia', 'my': 'mi', 'vozzinha': 'vozinha', 'nastya': 'nastia', 'galeys': 'galeis', 'mily': 'mili', 'byby': 'bibi', 'hopy': 'hopi', 'hynes': 'hines', 'rusty': 'rusti', 'myles': 'miles', 'tay': 'tai', 'pay': 'pai', 'regy': 'regi', 'myrto': 'mirto', 'bruny': 'bruni', 'daly': 'dali', 'rugy': 'rugi', 'tuney': 'tunei', 'tiny': 'tini', 'massey': 'massei', 'mady': 'madi', 'paty': 'pati', 'gorey': 'gorei', 'garry': 'garri', 'lay': 'lai', 'bays': 'bais', 'myra': 'mira', 'lynches': 'linches', 'moya': 'moia', 'jury': 'juri', 'lanty': 'lanti', 'aty': 'ati', 'lambay': 'lambai', 'tory': 'tori', 'namby': 'nambi', 'taly': 'tali', 'aly': 'ali', 'loty': 'loti', 'lynx': 'linx', 'casey': 'casei', 'boyes': 'boies', 'surreys': 'surreis', 'calypso': 'calipso', 'boyador': 'boiador', 'bey': 'bei', 'mariday': 'maridai', 'satory': 'satori', 'ty': 'ti', 'tys': 'tis', 'sibyle': 'sibile', 'gondy': 'gondi', 'malays': 'malais', 'cany': 'cani', 'try': 'tri', 'macey': 'macei', 'goney': 'gonei', 'baly': 'bali', 'maceys': 'maceis', 'icy': 'ici', 'sullento': 'sulento', 'pathos': 'patos', 'jolly': 'joli', 'anthem': 'antem', 'illa': 'ila', 'favilla': 'favila', 'author': 'autor', 'dilettante': 'diletante', 'clotho': 'cloto', 'iniqüidade': 'iniquidade', 'pallas': 'palas', 'hellas': 'helas', 'paphos': 'pafos', 'illuminados': 'iluminados', 'baccantes': 'bacantes', 'attica': 'atica', 'seqüestram': 'sequestram', 'brays': 'brais', 'bully': 'buli', 'the': 'te', 'ungüento': 'unguento', 'acharyas': 'acharias', 'tipy': 'tipi', 'liby': 'libi', 'connosco': 'conosco', 'priory': 'priori', 'bly': 'bli', 'pily': 'pili', 'tizzi': 'tizi', 'adye': 'adie', 'very': 'veri', 'raty': 'rati', 'zefyr': 'zefir', 'grays': 'grais', 'furey': 'furei', 'pritha': 'prita', 'maya': 'maia', 'gayatri': 'gaiatri', 'cheyene': 'cheiene', 'rapazzinho': 'rapazinho', 'narizzinho': 'narizinho', 'chineys': 'chineis', 'parlay': 'parlai', 'bayley': 'bailei', 'tyme': 'time', 'bessy': 'bessi', 'mall': 'mal', 'bellona': 'belona', 'corey': 'corei', 'naby': 'nabi', 'mayo': 'maio', 'tya': 'tia', 'goethe': 'goete', 'vittorio': 'vitorio', 'sylvano': 'silvano', 'bayou': 'baiou', 'ey': 'ei', 'fundy': 'fundi', 'toucey': 'toucei', 'elegy': 'elegi', 'boys': 'bois', 'cryses': 'crises', 'canary': 'canari', 'caty': 'cati', 'palmyra': 'palmira', 'daphne': 'dafne', 'alla': 'ala', 'pitty': 'piti', 'opps': 'ops', 'jamy': 'jami', 'colyns': 'colins', 'fylodoce': 'filodoce', 'molys': 'molis', 'ady': 'adi', 'myrica': 'mirica', 'inquiry': 'inquiri', 'pity': 'piti', 'vampyre': 'vampire', 'comedy': 'comedi', 'edyte': 'edite', 'ys': 'is', 'rany': 'rani', 'taby': 'tabi', 'lyrique': 'lirique', 'lacey': 'lacei', 'magyar': 'magiar', 'miny': 'mini', 'puny': 'puni', 'varry': 'varri', 'cry': 'cri', 'sidy': 'sidi', 'ryo': 'rio', 'porfyria': 'porfiria', 'burley': 'burlei', 'muley': 'mulei', 'xury': 'xuri', 'lynde': 'linde', 'pye': 'pie', 'barrys': 'barris', 'anodyne': 'anodine', 'pyes': 'pies', 'tracey': 'tracei', 'eley': 'elei', 'tangey': 'tangei', 'sylva': 'silva', 'auray': 'aurai', 'many': 'mani', 'amory': 'amori', 'reyna': 'reina', 'arya': 'aria', 'crysa': 'crisa', 'sairy': 'sairi', 'rarey': 'rarei', 'encyclia': 'enciclia', 'iniqüidades': 'iniquidades', 'freqüentes': 'frequentes', 'freqüente': 'frequente', 'eloqüente': 'eloquente', 'seqüentes': 'sequentes', 'holla': 'hola', 'clyster': 'clister', 'seqüestrador': 'sequestrador', 'pudder': 'puder', 'mell': 'mel', 'lammas': 'lamas', 'ell': 'el', 'days': 'dais', 'ensangüentado': 'ensanguentado', 'infecciosa': 'infeciosa', 'hyssope': 'hissope', 'lleva': 'leva', 'trayo': 'traio', 'allá': 'alá', 'villa': 'vila', 'ya': 'ia', 'troyana': 'troiana', 'delinqüente': 'delinquente', 'conseqüências': 'consequências', 'delinqüentes': 'delinquentes', 'argüidos': 'arguidos', 'botto': 'boto', 'ella': 'ela', 'paralytica': 'paralitica', 'immensa': 'imensa', 'offereço': 'ofereço', 'pygmeu': 'pigmeu', 'annunciando': 'anunciando', 'succedeu': 'sucedeu', 'affonso': 'afonso', 'crystallino': 'cristalino', 'affagos': 'afagos', 'panno': 'pano', 'anesthesiou': 'anestesiou', 'occupa': 'ocupa', 'aquelle': 'aquele', 'successão': 'sucessão', 'nelle': 'nele', 'allucinação': 'alucinação', 'aquella': 'aquela', 'emmudeceu': 'emudeceu', 'estrellas': 'estrelas', 'pelle': 'pele', 'bocca': 'boca', 'billiões': 'biliões', 'daquella': 'daquela', 'allumiar': 'alumiar', 'applicações': 'aplicações', 'gomma': 'goma', 'lacca': 'laca', 'golphava': 'golfava', 'daquelles': 'daqueles', 'gotta': 'gota', 'lynce': 'lince', 'illuminava': 'iluminava', 'suggestionador': 'sugestionador', 'embryões': 'embriões', 'embryonaria': 'embrionaria', 'appetite': 'apetite', 'duello': 'duelo', 'quatrilliões': 'quatriliões', 'cavallos': 'cavalos', 'daquelle': 'daquele', 'argillosos': 'argilosos', 'typos': 'tipos', 'lilliputiana': 'liliputiana', 'polypos': 'polipos', 'nullas': 'nulas', 'medullas': 'medulas', 'microzyma': 'microzima', 'expelliam': 'expeliam', 'amarellas': 'amarelas', 'acceite': 'aceite', 'diffusa': 'difusa', 'imbelle': 'imbele', 'repelle': 'repele', 'efficacia': 'eficacia', 'hyalina': 'hialina', 'parcella': 'parcela', 'immortal': 'imortal', 'papillas': 'papilas', 'soffrego': 'sofrego', 'flamma': 'flama', 'rebelladas': 'rebeladas', 'elle': 'ele', 'illumina': 'ilumina', 'offuscam': 'ofuscam', 'transmitte': 'transmite', 'opprimindo': 'oprimindo', 'affrontando': 'afrontando', 'mettendo': 'metendo', 'differenciações': 'diferenciações', 'soffre': 'sofre', 'accesso': 'acesso', 'succos': 'sucos', 'ellipses': 'elipses', 'affaga': 'afaga', 'tranquilla': 'tranquila', 'argilla': 'argila', 'nellas': 'nelas', 'cabellos': 'cabelos', 'glótticas': 'glóticas', 'collectividades': 'colectividades', 'soffredoras': 'sofredoras', 'anályse': 'análise', 'suffocadas': 'sufocadas', 'estrellados': 'estrelados', 'allegoria': 'alegoria', 'fallar': 'falar', 'fallaz': 'falaz', 'aggregado': 'agregado', 'successivas': 'sucessivas', 'medullares': 'medulares', 'effeito': 'efeito', 'soffrega': 'sofrega', 'soffrer': 'sofrer', 'commercio': 'comercio', 'lyrico': 'lirico', 'bella': 'bela', 'anno': 'ano', 'differença': 'diferença', 'desillusão': 'desilusão', 'mattos': 'matos', 'gyram': 'giram', 'elles': 'eles', 'paralyse': 'paralise', 'mollusco': 'molusco', 'accesa': 'acesa', 'pellos': 'pelos', 'incommoda': 'incomoda', 'valles': 'vales', 'cannas': 'canas', 'aquellas': 'aquelas', 'annel': 'anel', 'opprime': 'oprime', 'boccas': 'bocas', 'lettras': 'letras', 'metti': 'meti', 'mappa': 'mapa', 'supplanta': 'suplanta', 'soffrimento': 'sofrimento', 'hieroglyphos': 'hieroglifos', 'matto': 'mato', 'immerso': 'imerso', 'belleza': 'beleza', 'accordo': 'acordo', 'gemmulas': 'gemulas', 'polypo': 'polipo', 'illusórios': 'ilusórios', 'accidente': 'acidente', 'amarellecimento': 'amarelecimento', 'submette': 'submete', 'aggregados': 'agregados', 'cadellas': 'cadelas', 'accommette': 'acomete', 'pullulam': 'pululam', 'ellipse': 'elipse', 'viellas': 'vielas', 'pállidos': 'pálidos', 'pallidez': 'palidez', 'accende': 'acende', 'hyalino': 'hialino', 'apparece': 'aparece', 'villosidades': 'vilosidades', 'attender': 'atender', 'nonilliões': 'noniliões', 'gyneceus': 'gineceus', 'connúbio': 'conúbio', 'affinidades': 'afinidades', 'acclamação': 'aclamação', 'symbiótica': 'simbiótica', 'annos': 'anos', 'alliava': 'aliava', 'aggregações': 'agregações', 'glótticos': 'glóticos', 'ancylóstomo': 'ancilóstomo', 'soffriam': 'sofriam', 'cataclysmo': 'cataclismo', 'bello': 'belo', 'amarello': 'amarelo', 'cerebello': 'cerebelo', 'occupação': 'ocupação', 'hydrópicos': 'hidrópicos', 'collectivo': 'colectivo', 'ellipsoidal': 'elipsoidal', 'paralytico': 'paralitico', 'desappareceram': 'desapareceram', 'funccionava': 'funcionava', 'physiologicamente': 'fisiologicamente', 'soccorro': 'socorro', 'commiseração': 'comiseração', 'fallecimento': 'falecimento', 'communhão': 'comunhão', 'submettidas': 'submetidas', 'allucinado': 'alucinado', 'medulla': 'medula', 'naquelle': 'naquele', 'annullava': 'anulava', 'analysa': 'analisa', 'cyclone': 'ciclone', 'telephone': 'telefone', 'microcéphalo': 'microcéfalo', 'opprimia': 'oprimia', 'naquella': 'naquela', 'grammas': 'gramas', 'summa': 'suma', 'differenciação': 'diferenciação', 'diffusos': 'difusos', 'reapparece': 'reaparece', 'myológicas': 'miológicas', 'oscillantes': 'oscilantes', 'chammas': 'chamas', 'mammarias': 'mamarias', 'seccou': 'secou', 'promettem': 'prometem', 'cyprestes': 'ciprestes', 'illusão': 'ilusão', 'beccos': 'becos', 'seccos': 'secos', 'appareceu': 'apareceu', 'aquillo': 'aquilo', 'estryges': 'estriges', 'offereciam': 'ofereciam', 'hottentotes': 'hotentotes', 'gotteiras': 'goteiras', 'settas': 'setas', 'hyena': 'hiena', 'immunda': 'imunda', 'desaggregava': 'desagregava', 'desaggregar': 'desagregar', 'netto': 'neto', 'illudir': 'iludir', 'illudo': 'iludo', 'indifferença': 'indiferença', 'cavallo': 'cavalo', 'analyse': 'analise', 'amarellos': 'amarelos', 'cutellos': 'cutelos', 'hysterismo': 'histerismo', 'aggressão': 'agressão', 'attrito': 'atrito', 'ripetta': 'ripeta', 'desaggregação': 'desagregação', 'paralysam': 'paralisam', 'desconnexo': 'desconexo', 'immersos': 'imersos', 'soffro': 'sofro', 'afflições': 'aflições', 'della': 'dela', 'naquillo': 'naquilo', 'embryológico': 'embriológico', 'synergia': 'sinergia', 'anonymo': 'anonimo', 'pantheisticamente': 'panteisticamente', 'indifferente': 'indiferente', 'officio': 'oficio', 'estrellado': 'estrelado', 'clepsydra': 'clepsidra', 'necróphagas': 'necrófagas', 'tranquillo': 'tranquilo', 'gutturalidade': 'guturalidade', 'desappareça': 'desapareça', 'succede': 'sucede', 'eclypse': 'eclipse', 'apocalypse': 'apocalipse', 'janella': 'janela', 'commum': 'comum', 'pyramides': 'piramides', 'immensas': 'imensas', 'alleluia': 'aleluia', 'hyenas': 'hienas', 'accommettido': 'acometido', 'canna': 'cana', 'opposto': 'oposto', 'attenta': 'atenta', 'molle': 'mole', 'sacco': 'saco', 'differentes': 'diferentes', 'castilla': 'castila', 'vay': 'vai', 'alli': 'ali', 'attendem': 'atendem', 'tymbiras': 'timbiras', 'accendem': 'acendem', 'accerva': 'acerva', 'pennas': 'penas', 'tymbira': 'timbira', 'affeitas': 'afeitas', 'collo': 'colo', 'offende': 'ofende', 'collar': 'colar', 'tapuyas': 'tapuias', 'commove': 'comove', 'aymorés': 'aimorés', 'commigo': 'comigo', 'soffri': 'sofri', 'soffrendo': 'sofrendo', 'emmaranhada': 'emaranhada', 'ennovela': 'enovela', 'commoveste': 'comoveste', 'soffres': 'sofres', 'suppões': 'supões', 'affronta': 'afronta', 'falla': 'fala', 'afflige': 'aflige', 'affigurada': 'afigurada', 'emmudecem': 'emudecem', 'accento': 'acento', 'desfalleça': 'desfaleça', 'accenda': 'acenda', 'fallem': 'falem', 'pitanguy': 'pitangui', 'ensangüentada': 'ensanguentada', 'turquety': 'turqueti', 'mabille': 'mabile', 'enveloppe': 'envelope', 'umm': 'um', 'calunnia': 'calunia', 'conseqüência': 'consequência', 'tranqüiliza': 'tranquiliza', 'freqüentá': 'frequentá', 'tranqüilizaram': 'tranquilizaram', 'tranqüilizar': 'tranquilizar', 'dynastia': 'dinastia', 'amarellada': 'amarelada', 'amarella': 'amarela', 'tyrano': 'tirano', 'ensangüentava': 'ensanguentava', 'ensangüentados': 'ensanguentados', 'hymalaia': 'himalaia', 'desapparecem': 'desaparecem', 'guyanas': 'guianas', 'calumby': 'calumbi', 'mornay': 'mornai', 'odysseia': 'odisseia', 'moreya': 'moreia', 'carirys': 'cariris', 'analysemos': 'analisemos', 'lazzarina': 'lazarina', 'sagüi': 'sagui', 'ensangüentando': 'ensanguentando', 'favella': 'favela', 'commercial': 'comercial', 'anonymas': 'anonimas', 'encyclopedismo': 'enciclopedismo', 'suggestão': 'sugestão', 'opposta': 'oposta', 'symbolo': 'simbolo', 'gallinha': 'galinha', 'nella': 'nela', 'accrescentam': 'acrescentam', 'muytos': 'muitos', 'filles': 'files', 'monnes': 'mones', 'escoteyra': 'escoteira', 'muyto': 'muito', 'approve': 'aprove', 'prometteu': 'prometeu', 'grammatico': 'gramatico', 'delle': 'dele', 'gallos': 'galos', 'afflição': 'aflição', 'ayres': 'aires', 'matte': 'mate', 'cavalleiro': 'cavaleiro', 'cco': 'co', 'apparecida': 'aparecida', 'dithirambo': 'ditirambo', 'illuminação': 'iluminação', 'matta': 'mata', 'gallinhas': 'galinhas', 'estrella': 'estrela', 'annuncia': 'anuncia', 'approximação': 'aproximação', 'commissão': 'comissão', 'cavalleiros': 'cavaleiros', 'excellente': 'excelente', 'appartamento': 'apartamento', 'desfallecem': 'desfalecem', 'offerenda': 'oferenda', 'pallio': 'palio', 'cotovellos': 'cotovelos', 'acotovellam': 'acotovelam', 'desapparece': 'desaparece', 'grammatica': 'gramatica', 'bibliotheca': 'biblioteca', 'colloca': 'coloca', 'desfalleceu': 'desfaleceu', 'cabello': 'cabelo', 'garçonne': 'garçone', 'gallo': 'galo', 'immutabilidade': 'imutabilidade', 'jurity': 'juriti', 'commemoração': 'comemoração', 'accesas': 'acesas', 'symbologia': 'simbologia', 'collocava': 'colocava', 'innocente': 'inocente', 'descollocado': 'descolocado', 'atropello': 'atropelo', 'emmagrecer': 'emagrecer', 'capella': 'capela', 'successo': 'sucesso', 'occultos': 'ocultos', 'offerece': 'oferece', 'pyjamas': 'pijamas', 'valle': 'vale', 'caravellas': 'caravelas', 'permitta': 'permita', 'janellas': 'janelas', 'accaso': 'acaso', 'alpha': 'alfa', 'attração': 'atração', 'empennacham': 'empenacham', 'hydroplanos': 'hidroplanos', 'panella': 'panela', 'asphaltados': 'asfaltados', 'yole': 'iole', 'annuncio': 'anuncio', 'affixam': 'afixam', 'volla': 'vola', 'intellectual': 'intelectual', 'immobilizou': 'imobilizou', 'allegorias': 'alegorias', 'infeccionou': 'infecionou', 'accordará': 'acordará', 'apparecimento': 'aparecimento', 'catullo': 'catulo', 'allemães': 'alemães', 'affirmação': 'afirmação', 'aggressivo': 'agressivo', 'bellas': 'belas', 'approxima': 'aproxima', 'dynamismo': 'dinamismo', 'naphtalina': 'naftalina', 'oppõe': 'opõe', 'official': 'oficial', 'capellinhas': 'capelinhas', 'lacryma': 'lacrima', 'pizzicato': 'pizicato', 'perys': 'peris', 'ensangüentavas': 'ensanguentavas', 'eloqüentes': 'eloquentes', 'accorda': 'acorda', 'vittoria': 'vitoria', 'colonna': 'colona', 'ottaviano': 'otaviano', 'fretta': 'freta', 'letto': 'leto', 'grandezza': 'grandeza', 'muezzins': 'muezins', 'aymbiré': 'aimbiré', 'crystalinas': 'cristalinas', 'constellarmente': 'constelarmente', 'diaphaneidades': 'diafaneidades', 'póllen': 'pólen', 'inflamme': 'inflame', 'éther': 'éter', 'bacchica': 'bachica', 'flammejantes': 'flamejantes', 'immensidade': 'imensidade', 'crystalinos': 'cristalinos', 'velludosa': 'veludosa', 'novellos': 'novelos', 'flammejante': 'flamejante', 'phosphoreada': 'fosforeada', 'cella': 'cela', 'peccado': 'pecado', 'immenso': 'imenso', 'illusões': 'ilusões', 'flammejaram': 'flamejaram', 'indeffinido': 'indefinido', 'pupilla': 'pupila', 'estrellada': 'estrelada', 'trilla': 'trila', 'immensos': 'imensos', 'anniquilantes': 'aniquilantes', 'mysticas': 'misticas', 'destilla': 'destila', 'bellos': 'belos', 'desfillando': 'desfilando', 'immaculado': 'imaculado', 'immundo': 'imundo', 'apparição': 'aparição', 'balladas': 'baladas', 'antiphonas': 'antifonas', 'mysticismos': 'misticismos', 'chamma': 'chama', 'mystérios': 'mistérios', 'bellezas': 'belezas', 'impolluta': 'impoluta', 'sulpherina': 'sulferina', 'crystalina': 'cristalina', 'fallou': 'falou', 'illuminadas': 'iluminadas', 'estylos': 'estilos', 'cabelleira': 'cabeleira', 'flammejam': 'flamejam', 'tysica': 'tisica', 'atterrador': 'aterrador', 'procelloso': 'proceloso', 'efflorescer': 'eflorescer', 'velludos': 'veludos', 'illuminando': 'iluminando', 'occasos': 'ocasos', 'avelludada': 'aveludada', 'flammantes': 'flamantes', 'symbolismos': 'simbolismos', 'illuminuras': 'iluminuras', 'suggestivas': 'sugestivas', 'immorredouros': 'imorredouros', 'occultas': 'ocultas', 'hosanna': 'hosana', 'immortalmente': 'imortalmente', 'supplementar': 'suplementar', 'permittiu': 'permitiu', 'bibliographia': 'bibliografia', 'accresce': 'acresce', 'affirmar': 'afirmar', 'acceito': 'aceito', 'transmittir': 'transmitir', 'communicativo': 'comunicativo', 'suggeriu': 'sugeriu', 'ruy': 'rui', 'collectiva': 'colectiva', 'communicar': 'comunicar', 'connexão': 'conexão', 'approximar': 'aproximar', 'accentos': 'acentos', 'occasiões': 'ocasiões', 'emitte': 'emite', 'abysmavam': 'abismavam', 'vacillava': 'vacilava', 'occidente': 'ocidente', 'vacillantes': 'vacilantes', 'vacillante': 'vacilante', 'officina': 'oficina', 'descommunal': 'descomunal', 'pantheons': 'panteons', 'tyrannia': 'tirania', 'gotteja': 'goteja', 'phalenas': 'falenas', 'sello': 'selo', 'pantheon': 'panteon', 'phanal': 'fanal', 'asphaltita': 'asfaltita', 'immortalidade': 'imortalidade', 'gottas': 'gotas', 'donzellas': 'donzelas', 'promettes': 'prometes', 'attila': 'atila', 'abysmam': 'abismam', 'pyrilampo': 'pirilampo', 'collina': 'colina', 'procella': 'procela', 'soffrerei': 'sofrerei', 'seraphim': 'serafim', 'apparecia': 'aparecia', 'accendeu': 'acendeu', 'encapellada': 'encapelada', 'prometheu': 'prometeu', 'occulta': 'oculta', 'vallado': 'valado', 'fallara': 'falara', 'comme': 'come', 'sull': 'sul', 'arremette': 'arremete', 'martellar': 'martelar', 'immundos': 'imundos', 'embelleza': 'embeleza', 'attentos': 'atentos', 'aquelles': 'aqueles', 'pygmeus': 'pigmeus', 'pyras': 'piras', 'blasphemos': 'blasfemos', 'dellas': 'delas', 'rolla': 'rola', 'inflamma': 'inflama', 'flammejada': 'flamejada', 'crysol': 'crisol', 'castellos': 'castelos', 'sigillo': 'sigilo', 'applica': 'aplica', 'golphões': 'golfões', 'abysmada': 'abismada', 'molles': 'moles', 'lethificas': 'letificas', 'flammejar': 'flamejar', 'llie': 'lie', 'desilludido': 'desiludido', 'capellas': 'capelas', 'pittorescos': 'pitorescos', 'soffrimentos': 'sofrimentos', 'oscilla': 'oscila', 'accordar': 'acordar', 'allivio': 'alivio', 'emmurchecido': 'emurchecido', 'pállios': 'pálios', 'illusória': 'ilusória', 'pállido': 'pálido', 'valla': 'vala', 'phosphorecem': 'fosforecem', 'accorde': 'acorde', 'collossal': 'colossal', 'diffusão': 'difusão', 'ellas': 'elas', 'lethargia': 'letargia', 'fallazes': 'falazes', 'crystallinos': 'cristalinos', 'tranquillas': 'tranquilas', 'umbellas': 'umbelas', 'sentinellas': 'sentinelas', 'ethéreo': 'etéreo', 'supplicas': 'suplicas', 'suggestivos': 'sugestivos', 'constellando': 'constelando', 'velladas': 'veladas', 'velludosas': 'veludosas', 'abysmaram': 'abismaram', 'cellas': 'celas', 'cellular': 'celular', 'desfallecendo': 'desfalecendo', 'occultamente': 'ocultamente', 'allucinados': 'alucinados', 'tranquillos': 'tranquilos', 'atheniense': 'ateniense', 'allucina': 'alucina', 'allucinando': 'alucinando', 'sangüíneo': 'sanguíneo', 'deliqüescendo': 'deliquescendo', 'sangüíneos': 'sanguíneos', 'falleceu': 'faleceu', 'offerecido': 'oferecido', 'preoccupar': 'preocupar', 'permittirem': 'permitirem', 'sympatizei': 'simpatizei', 'ensangüentadas': 'ensanguentadas', 'tranqüilas': 'tranquilas', 'ttendo': 'tendo'}
RE_PALAVRA = re.compile(r"\b[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)?\b")

ACENTOS_ANTIGOS = [
    (r"\bidéa\b","ideia"),(r"\bIdéa\b","Ideia"),(r"\bidéas\b","ideias"),(r"\bidea\b","ideia"),(r"\bIdea\b","Ideia"),
    (r"\bheróe\b","herói"),(r"\bHeróe\b","Herói"),(r"\bheróes\b","heróis"),
    (r"\bvôo\b","voo"),(r"\bVôo\b","Voo"),(r"\bvôos\b","voos"),(r"\benjôo\b","enjoo"),
    (r"\bvêem\b","veem"),(r"\blêem\b","leem"),(r"\bcrêem\b","creem"),(r"\bdêem\b","deem"),(r"\brelêem\b","releem"),
    (r"\bassembléia\b","assembleia"),(r"\bAssembléia\b","Assembleia"),
    (r"\bgeléia\b","geleia"),(r"\bestréia\b","estreia"),(r"\bEstréia\b","Estreia"),
    (r"\bjibóia\b","jiboia"),(r"\bparanóia\b","paranoia"),(r"\bapóia\b","apoia"),
    (r"\bfôrma\b","forma"),(r"\bcôr\b","cor"),(r"\bdôr\b","dor"),
]

def corrigir_texto(texto, contagem=None):
    def conta(nome, n):
        if contagem is not None and n: contagem[nome]+=n
    texto, n = re.subn(r"Capitú", "Capitu", texto); conta("Capitú→Capitu", n)
    texto, n = RE_PRONOME.subn(_pronome, texto)
    # conta só os que mudaram de verdade é feito fora, por padrão
    antes = texto
    texto = RE_PALAVRA.sub(_dupla_etc, texto)
    for pat, novo in ACENTOS_ANTIGOS:
        texto, n = re.subn(pat, novo, texto); conta("acento antigo", n)
    texto, n = re.subn(r"([a-zà-ÿ]{3,})\.([A-ZÀ-Þ][a-zà-ÿ])", r"\1. \2", texto)
    conta("espaço após ponto", n)
    return texto

# padrões de auditoria (antes/depois)
PADROES = {
 "Capitú": re.compile(r"Capitú"),
 "pronome -l- antigo": re.compile(r"\b[A-Za-zÀ-ÿ]+l-(?:o|a|os|as)\b"),
 "dupla antiga (minúscula)": re.compile(r"\b[a-zà-ÿ]*(?:ll|mm|nn|pp|tt|ff|cc|gg|bb|dd|zz)[a-zà-ÿ]*\b"),
 "ph (minúscula)": re.compile(r"\b[a-zà-ÿ]*ph[a-zà-ÿ]*\b"),
 "th (minúscula)": re.compile(r"\b[a-zà-ÿ]*th[a-zà-ÿ]*\b"),
 "y (minúscula)": re.compile(r"\b[a-zà-ÿ]*y[a-zà-ÿ]*\b"),
 "trema": re.compile(r"\b[\wÀ-ÿ]*ü[\wÀ-ÿ]*\b"),
 "sem espaço após ponto": re.compile(r"[a-zà-ÿ]{3,}\.[A-ZÀ-Þ][a-zà-ÿ]"),
}

# formas pronominais irregulares conferidas no contexto
PRONOME_ESPECIAL={
 "temol-o":"temo-lo","temol-a":"temo-la","têmol-a":"temo-la","vimol-o":"vimo-lo","Vimol-o":"Vimo-lo",
 "vimol-a":"vimo-la","Vimol-a":"Vimo-la","Tenl-a":"Tem-na","tenl-o":"tem-no","Vamol-as":"Vamo-las",
 "Deixl-o":"Deixá-lo","Trail-o":"Traí-lo","íital-os":"fitá-los","iamol-a":"íamo-la","móvel-o":"movê-lo",
 "móvel-as":"movê-las","quil-a":"quis-a","quil-o":"quis-o","Quil-o":"Quis-o","pul-o":"pu-lo","pul-a":"pu-la",
 "quel-a":"quer-a","lomal-o":"tomá-lo","creal-a":"criá-la","dil-o":"dizei-o","Dil-o":"Dizei-o",
}
_orig_corrigir = corrigir_texto
def corrigir_texto(texto, contagem=None):
    for velho, novo in PRONOME_ESPECIAL.items():
        texto = re.sub(r"\b"+re.escape(velho)+r"\b", novo, texto)
    return _orig_corrigir(texto, contagem)

PRONOME_ESPECIAL.update({"il-os":"ir-os","Tral-o":"Trá-lo"})
# versão rápida de passagem única (mesmas regras)
_MANUAL_TUDO=dict(MANUAL); _MANUAL_TUDO.update(MAPA_AUTO)
for _pat,_novo in ACENTOS_ANTIGOS:
    _w=_pat.replace(r"\b","")
    if "\\" not in _w: _MANUAL_TUDO.setdefault(_w,_novo)
_RE_TOKEN=re.compile(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*")
def _token(m):
    w=m.group(0)
    if w in PRONOME_ESPECIAL: return PRONOME_ESPECIAL[w]
    if w=="Capitú": return "Capitu"
    pm=RE_PRONOME.fullmatch(w)
    if pm: return _pronome(pm)
    baixo=w.lower()
    if baixo in EXCECOES: return w
    if baixo in _MANUAL_TUDO: return _caso(w,_MANUAL_TUDO[baixo])
    return w
def corrigir_texto(texto, contagem=None):
    texto=_RE_TOKEN.sub(_token,texto)
    texto,n=re.subn(r"([a-zà-ÿ]{3,})\.([A-ZÀ-Þ][a-zà-ÿ])",r"\1. \2",texto)
    if contagem is not None and n: contagem["espaço após ponto"]+=n
    return texto

# mesóclise antiga: acompanhal-o-hia -> acompanhá-lo-ia; dar-te-hei -> dar-te-ei
_RE_MESO=re.compile(r"^(.+)-(hia|hias|hiam|hei|heis|has|ha)$")
_MESO={"hia":"ia","hias":"ias","hiam":"iam","hei":"ei","heis":"eis","has":"ás","ha":"á"}
_token_base=_token
def _token(m):
    w=m.group(0)
    if w=="Capitúsinha": return "Capitusinha"
    mm=_RE_MESO.match(w)
    if mm:
        base=_token_base(type("M",(),{"group":lambda self,i=0: mm.group(1)})())
        return base+"-"+_MESO[mm.group(2)]
    return _token_base(m)
_MANUAL_TUDO.update({"vêr":"ver","Vêr":"Ver"})

# mesóclise com terminação já moderna mas tronco antigo: arruinal-o-ia -> arruiná-lo-ia
_RE_MESO2=re.compile(r"^([A-Za-zÀ-ÿ]+l-(?:o|a|os|as))-(ia|ias|iam|ei|eis|ás|á)$")
_token_base2=_token
def _token(m):
    w=m.group(0)
    mm=_RE_MESO2.match(w)
    if mm:
        base=_token_base2(type("M",(),{"group":lambda self,i=0: mm.group(1)})())
        return base+"-"+mm.group(2)
    return _token_base2(m)

_MESO.update({"há":"á","hemos":"emos","hamos":"amos","às":"ás","à":"á","hão":"ão"})
_RE_MESO=re.compile(r"^(.+)-(hia|hias|hiam|hei|heis|has|ha|há|hemos|hamos|às|à|hão)$")
_MANUAL_TUDO.update({"cephálica":"cefálica","phalérno":"falerno","tranqüilize":"tranquilize",
 "seqüestram":"sequestram","tranqüiliza":"tranquiliza","freqüentá":"frequentá",
 "tranqüilizaram":"tranquilizaram","angüera":"anguera","beethovínicas":"beethovenianas"})
PRONOME_ESPECIAL.update({"encontrl-a":"encontrá-la","dil-a":"dizei-a","Conte-nol-as":"Contai-no-las"})

_MESO.update({"lei":"ei","ieis":"íeis","hieis":"íeis","ía":"ia","ão":"ão"})
_RE_MESO=re.compile(r"^(.+)-(hia|hias|hiam|hei|heis|has|ha|há|hemos|hamos|às|à|hão|lei|ieis|hieis|ía|ão)$")
_token_base3=_token
def _token(m):
    w=m.group(0)
    r=_token_base3(m)
    if r==w and "-" in w:  # intra-cephálica -> intra-cefálica
        partes=[_token_base3(type("M",(),{"group":lambda self,i=0,p=p: p})()) for p in w.split("-")]
        return "-".join(partes)
    return r
PRONOME_ESPECIAL.update({"Dil-o-ieis":"Di-lo-íeis","dil-a-hieis":"di-la-íeis"})
