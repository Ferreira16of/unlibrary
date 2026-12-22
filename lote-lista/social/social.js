/* ============================================================
   Perfis públicos de leitores, seguir leitores e grupos de
   leitura por gênero. Dados reais no Supabase
   (perfis_publicos, seguir_leitores, grupos, grupo_membros,
   grupo_mensagens + views estante_publica_leitor e
   seguir_contagens), RLS: perfil só aparece se o dono ligou
   perfil_publico; estante e "lendo" só com opt-in próprio,
   desligar some na hora; seguir só perfil público e só a
   própria linha; grupo lê todo mundo, escreve só membro
   logado, apaga só a própria mensagem. Email nunca aparece.
   Conversa do grupo atualiza por polling curto (8s) com a
   página aberta e visível, igual ao clube. Prefixo social-
   em tudo pra não colidir com as outras frentes.
   ============================================================ */
(function () {
  if (window.__unlibSocial) return;
  window.__unlibSocial = true;

  const socialEstados = ["lendo", "lido", "quero-ler"];
  const socialRotulosEstado = { lendo: "Lendo agora", lido: "Já leu", "quero-ler": "Quer ler" };
  let socialRelogioGrupo = null;
  let socialGrupoAberto = null; /* { dados, souMembro } */
  let socialAssinaturaMsgs = null;
  let socialMeuPerfil = undefined; /* undefined = não buscado; null = não tem */

  const socialQuando = iso => {
    const d = new Date(iso), hoje = new Date();
    const hora = d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
    return d.toDateString() === hoje.toDateString() ? "hoje, " + hora
      : d.toLocaleDateString("pt-BR", { day: "numeric", month: "short" }) + ", " + hora;
  };
  const socialNomeDe = p => ((p && p.nome) || "").trim() || (p && p.apelido) || "leitor da UnLibrary";
  const socialInicial = nome => (String(nome || "U").trim().charAt(0) || "U").toUpperCase();
  const socialPlural = (n, um, muitos) => n + " " + (n === 1 ? um : muitos);

  /* Livros do gênero do grupo, contados no catálogo real.
     "Contos" junta Conto+Contos; "Terror e horror" junta os
     gêneros de terror/horror do acervo; o resto é exato. */
  function socialLivrosDoGrupo(grupo) {
    if (!CATALOGO.length) return [];
    const alvo = semAcento(grupo.genero);
    return CATALOGO.filter(l => {
      const g = semAcento(l.genero);
      if (grupo.slug === "terror") return g.includes("terror") || g.includes("horror");
      if (grupo.slug === "contos") return g === "conto" || g === "contos";
      return g === alvo;
    }).sort((a, b) => (b.destaque ? 1 : 0) - (a.destaque ? 1 : 0) ||
      (a.ordem ?? 9999) - (b.ordem ?? 9999));
  }
  const socialLivroPorSlug = slug => CATALOGO.find(l => l.slug === slug) || null;

  async function socialBuscarMeuPerfil(forcar) {
    if (!sessao) { socialMeuPerfil = null; return null; }
    if (socialMeuPerfil !== undefined && !forcar &&
        socialMeuPerfil && socialMeuPerfil.user_id === sessao.user.id)
      return socialMeuPerfil;
    try {
      const linhas = await lerAutenticado(
        "perfis_publicos?select=*&user_id=eq." + sessao.user.id);
      socialMeuPerfil = linhas[0] || null;
    } catch { socialMeuPerfil = null; }
    return socialMeuPerfil;
  }
  /* Nome que assina mensagem de grupo: nome do perfil público,
     senão nome da conta. Nunca o email. */
  async function socialNomeAssinatura() {
    const meu = await socialBuscarMeuPerfil(false);
    if (meu && (meu.nome || "").trim()) return meu.nome.trim().slice(0, 80);
    const nome = await nomeAutorAtual();
    return (nome || "leitor da UnLibrary").slice(0, 80);
  }

  /* ---------- #/grupos ---------- */
  async function socialDesenharGrupos() {
    const caixa = $("#conteudo-grupos");
    if (!caixa) return;
    caixa.innerHTML =
      '<div class="social-cabeca"><p class="sobrelinha">Grupos de leitura</p>' +
      "<h1>Uma mesa pra <em>cada gênero</em>.</h1>" +
      '<p class="intro">Romance, poesia, terror, conto de fadas: entra no grupo do que você ' +
      "gosta de ler, conta o que achou e pega a próxima leitura na conversa. " +
      "<strong>Sem pressa e sem spoiler sem aviso.</strong></p></div>" +
      '<div class="aviso aviso-carregando"><p class="grande">Arrumando as mesas…</p>' +
      "<p>Um instante, estamos contando os livros de cada gênero.</p></div>";
    let grupos, membros, mensagens, leitores, meusGrupos = [];
    try {
      [grupos, membros, mensagens, leitores] = await Promise.all([
        lerPublico("grupos?select=*&order=nome.asc"),
        lerPublico("grupo_membros?select=grupo_id"),
        lerPublico("grupo_mensagens?select=grupo_id"),
        lerPublico("perfis_publicos?select=user_id,apelido,nome,bio&order=atualizado_em.desc&limit=24"),
      ]);
      if (sessao) {
        try {
          meusGrupos = (await lerAutenticado(
            "grupo_membros?select=grupo_id&user_id=eq." + sessao.user.id))
            .map(m => m.grupo_id);
        } catch {}
      }
    } catch {
      if (rotaAtual !== "grupos") return;
      caixa.innerHTML = '<div class="social-vazio"><strong>Não consegui abrir os grupos agora.</strong>' +
        "A conexão tropeçou no caminho. Tenta de novo daqui a pouco.</div>";
      return;
    }
    if (rotaAtual !== "grupos") return;
    const contaPor = linhas => linhas.reduce((m, l) =>
      (m[l.grupo_id] = (m[l.grupo_id] || 0) + 1, m), {});
    const membrosPor = contaPor(membros), mensagensPor = contaPor(mensagens);
    const cartoes = grupos.map(g => {
      const livros = socialLivrosDoGrupo(g);
      const capas = livros.slice(0, 5).map(l =>
        '<img src="' + escapar(capaDe(l)) + '" alt="" loading="lazy"' +
        (l.capa_externa_url ? ' referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=\'' +
          escapar(capaLocalDe(l)) + '\'"' : "") + ">").join("");
      return '<a class="social-grupo-cartao" href="#/grupo/' + escapar(g.slug) + '">' +
        '<span class="social-grupo-capas" aria-hidden="true">' + capas + "</span>" +
        '<span class="social-grupo-corpo">' +
        (meusGrupos.includes(g.id) ? '<span class="social-selo-entrou">Você está neste grupo</span>' : "") +
        "<h2>" + escapar(g.nome) + "</h2><p>" + escapar(g.descricao) + "</p>" +
        '<span class="social-numeros">' +
        "<span><strong>" + (CATALOGO.length ? livros.length : "—") + "</strong> " +
          (livros.length === 1 ? "livro no acervo" : "livros no acervo") + "</span>" +
        "<span><strong>" + (membrosPor[g.id] || 0) + "</strong> " +
          ((membrosPor[g.id] || 0) === 1 ? "leitor" : "leitores") + "</span>" +
        "<span><strong>" + (mensagensPor[g.id] || 0) + "</strong> " +
          ((mensagensPor[g.id] || 0) === 1 ? "mensagem" : "mensagens") + "</span>" +
        "</span></span></a>";
    }).join("");
    const leitoresHTML = leitores.length
      ? '<div class="social-leitores">' + leitores.map(p =>
          '<a class="social-leitor-cartao" href="#/leitor/' + escapar(p.apelido) + '">' +
          '<span class="social-avatar" aria-hidden="true">' + escapar(socialInicial(socialNomeDe(p))) + "</span>" +
          '<span class="quem"><span class="nome">' + escapar(socialNomeDe(p)) + "</span><br>" +
          '<span class="apelido">@' + escapar(p.apelido) + "</span>" +
          (p.bio ? '<span class="bio">' + escapar(p.bio) + "</span>" : "") +
          "</span></a>").join("") + "</div>"
      : '<div class="social-vazio"><strong>Ninguém abriu o perfil ainda.</strong>' +
        "Perfil aqui é escolha de cada um: nasce privado e só aparece se a pessoa ligar. " +
        (sessao
          ? 'Quer ser o primeiro? <a href="#/conta">Abre o seu na sua conta</a>.'
          : '<a href="#/criar-conta">Cria sua conta</a> e abre o seu quando quiser.') +
        "</div>";
    caixa.innerHTML =
      '<div class="social-cabeca"><p class="sobrelinha">Grupos de leitura</p>' +
      "<h1>Uma mesa pra <em>cada gênero</em>.</h1>" +
      '<p class="intro">Romance, poesia, terror, conto de fadas: entra no grupo do que você ' +
      "gosta de ler, conta o que achou e pega a próxima leitura na conversa. " +
      "<strong>Sem pressa e sem spoiler sem aviso.</strong></p></div>" +
      '<div class="social-grade-grupos">' + cartoes + "</div>" +
      '<section class="social-secao"><p class="sobrelinha">Leitores</p>' +
      "<h2>Quem já <em>abriu a ficha</em></h2>" +
      '<p class="intro">Estes leitores ligaram o perfil público por vontade própria. ' +
      "Abre a ficha, vê o que a pessoa deixou público e segue pra acompanhar a leitura dela.</p>" +
      leitoresHTML + "</section>";
  }

  /* ---------- #/grupo/<slug> ---------- */
  const socialRegrasHTML =
    '<div class="social-cartao"><h2>Convivência da mesa</h2><ul class="social-regras">' +
    "<li><strong>Spoiler só com aviso.</strong> Conta até que capítulo vai antes de entregar o final.</li>" +
    "<li><strong>Discorda do livro, não da pessoa.</strong> Gosto não se discute no grito.</li>" +
    "<li><strong>Sem spam nem link solto.</strong> Indicação boa vem com o porquê.</li>" +
    "<li><strong>Mensagem sua, você apaga.</strong> Errou, escreveu no grupo errado, mudou de ideia: apaga e pronto.</li>" +
    "</ul></div>";

  async function socialDesenharGrupo(chave) {
    const caixa = $("#conteudo-grupo");
    if (!caixa) return;
    socialGrupoAberto = null;
    socialAssinaturaMsgs = null;
    caixa.innerHTML = '<div class="aviso aviso-carregando"><p class="grande">Abrindo o grupo…</p>' +
      "<p>Um instante.</p></div>";
    const ehUuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(chave);
    let grupo = null;
    try {
      grupo = (await lerPublico("grupos?select=*&" +
        (ehUuid ? "id=eq." + encodeURIComponent(chave)
                : "slug=eq." + encodeURIComponent(chave))))[0] || null;
    } catch {}
    if (rotaAtual !== "grupo") return;
    if (!grupo) {
      caixa.innerHTML = '<div class="social-vazio"><strong>Esse grupo não existe.</strong>' +
        'O endereço parece incompleto. <a href="#/grupos">Volta pros grupos</a> e escolhe uma mesa.</div>';
      return;
    }
    document.title = grupo.nome + " · Grupo de leitura · UnLibrary";
    const livros = socialLivrosDoGrupo(grupo);
    caixa.innerHTML =
      '<p class="migalha"><a href="#/grupos">Grupos</a> · ' + escapar(grupo.genero) + "</p>" +
      '<section class="social-grupo-topo"><p class="sobrelinha">Grupo de leitura</p>' +
      "<h1>" + escapar(grupo.nome) + "</h1>" +
      '<p class="descricao">' + escapar(grupo.descricao) + "</p>" +
      '<div class="social-numeros" id="social-grupo-numeros">' +
      "<span><strong>" + (CATALOGO.length ? livros.length : "—") + "</strong> " +
        (livros.length === 1 ? "livro deste gênero no acervo" : "livros deste gênero no acervo") + "</span>" +
      '<span id="social-grupo-membros-conta"></span></div>' +
      '<div class="social-grupo-acoes" id="social-grupo-acoes"></div>' +
      '<p class="social-status" id="social-grupo-status" role="status"></p></section>' +
      '<div class="social-grupo-grade"><div class="social-grupo-coluna">' +
      '<h2 class="social-conversa-titulo">A conversa</h2>' +
      '<p class="social-conversa-intro">O que o pessoal anda lendo, relendo e discutindo. ' +
      "A conversa se atualiza sozinha enquanto você está aqui.</p>" +
      '<div class="clube-conversa"><div class="clube-mensagens" id="social-grupo-mensagens" aria-live="polite">' +
      '<div class="clube-vazio"><strong>Carregando a conversa…</strong></div></div>' +
      '<div id="social-grupo-form-area"></div></div>' +
      (livros.length
        ? '<section class="social-secao"><p class="sobrelinha">Pra puxar assunto</p>' +
          "<h2>Do acervo, <em>pra esta mesa</em></h2>" +
          '<p class="intro">Alguns livros de ' + escapar(grupo.genero.toLowerCase()) +
          " que já estão na casa. Leu algum? Conta na conversa.</p>" +
          gradeHTML(livros.slice(0, 8)) + "</section>"
        : "") +
      '</div><aside class="social-grupo-lateral">' +
      '<div class="social-cartao"><h2>Quem está na mesa</h2><div id="social-grupo-membros">' +
      '<p>Carregando…</p></div></div>' +
      socialRegrasHTML +
      "</aside></div>";
    socialGrupoAberto = { dados: grupo, souMembro: false };
    await socialCarregarGrupo(true);
  }

  async function socialCarregarGrupo(primeira) {
    if (!socialGrupoAberto || rotaAtual !== "grupo") return;
    const grupo = socialGrupoAberto.dados;
    let membros, mensagens;
    try {
      [membros, mensagens] = await Promise.all([
        lerPublico("grupo_membros?select=user_id,entrou_em&grupo_id=eq." + grupo.id +
          "&order=entrou_em.asc"),
        lerPublico("grupo_mensagens?select=id,user_id,nome,texto,criado_em&grupo_id=eq." +
          grupo.id + "&order=criado_em.asc&limit=200"),
      ]);
    } catch { return; }
    if (rotaAtual !== "grupo" || !socialGrupoAberto ||
        socialGrupoAberto.dados.id !== grupo.id) return;
    socialGrupoAberto.souMembro = !!(sessao &&
      membros.some(m => m.user_id === sessao.user.id));
    socialDesenharAcoesGrupo();
    socialDesenharFormGrupo();
    const conta = $("#social-grupo-membros-conta");
    if (conta) conta.innerHTML = "<strong>" + membros.length + "</strong> " +
      (membros.length === 1 ? "leitor na mesa" : "leitores na mesa") +
      " · <strong>" + mensagens.length + "</strong> " +
      (mensagens.length === 1 ? "mensagem" : "mensagens");
    await socialDesenharMembrosGrupo(membros);
    socialDesenharMensagensGrupo(mensagens, primeira);
  }

  function socialDesenharAcoesGrupo() {
    const area = $("#social-grupo-acoes");
    if (!area || !socialGrupoAberto) return;
    if (!sessao) {
      area.innerHTML = '<a class="botao-principal" href="#/entrar">Entrar pra participar</a>' +
        '<a class="botao-secundario" href="#/criar-conta">Criar conta</a>';
      return;
    }
    area.innerHTML = socialGrupoAberto.souMembro
      ? '<button type="button" class="botao-secundario" id="social-sair-grupo">Sair do grupo</button>'
      : '<button type="button" class="botao-principal" id="social-entrar-grupo">Entrar no grupo</button>';
    const entrar = $("#social-entrar-grupo"), sair = $("#social-sair-grupo");
    const status = $("#social-grupo-status");
    if (entrar) entrar.addEventListener("click", async () => {
      entrar.disabled = true; entrar.textContent = "Entrando…";
      try {
        await escreverBanco("grupo_membros", "POST",
          { grupo_id: socialGrupoAberto.dados.id, user_id: sessao.user.id },
          "return=minimal");
        if (status) status.textContent = "Pronto, você sentou na mesa. Conta o que anda lendo.";
        await socialCarregarGrupo(false);
      } catch {
        entrar.disabled = false; entrar.textContent = "Entrar no grupo";
        if (status) { status.className = "social-status erro";
          status.textContent = "Não consegui te colocar no grupo agora. Tenta de novo."; }
      }
    });
    if (sair) sair.addEventListener("click", async () => {
      if (sair.dataset.confirmando !== "1") {
        sair.dataset.confirmando = "1";
        sair.textContent = "Sair mesmo? Suas mensagens ficam";
        return;
      }
      sair.disabled = true; sair.textContent = "Saindo…";
      try {
        await escreverBanco("grupo_membros?grupo_id=eq." + socialGrupoAberto.dados.id +
          "&user_id=eq." + sessao.user.id, "DELETE", null, "return=minimal");
        if (status) status.textContent = "Você saiu do grupo. A mesa continua aqui se quiser voltar.";
        await socialCarregarGrupo(false);
      } catch {
        sair.disabled = false; sair.dataset.confirmando = "";
        sair.textContent = "Sair do grupo";
      }
    });
  }

  async function socialDesenharMembrosGrupo(membros) {
    const area = $("#social-grupo-membros");
    if (!area) return;
    if (!membros.length) {
      area.innerHTML = "<p>Ninguém sentou ainda. A primeira cadeira é de quem chegar.</p>";
      return;
    }
    let publicos = [];
    try {
      publicos = await lerPublico("perfis_publicos?select=user_id,apelido,nome&user_id=in.(" +
        membros.map(m => m.user_id).join(",") + ")");
    } catch {}
    if (rotaAtual !== "grupo") return;
    const porId = {};
    publicos.forEach(p => { porId[p.user_id] = p; });
    const visiveis = membros.filter(m => porId[m.user_id]);
    const ocultos = membros.length - visiveis.length;
    area.innerHTML =
      (visiveis.length
        ? '<ul class="social-membros">' + visiveis.map(m => {
            const p = porId[m.user_id];
            return "<li>" + '<span class="social-avatar-mini" aria-hidden="true">' +
              escapar(socialInicial(socialNomeDe(p))) + "</span>" +
              '<a href="#/leitor/' + escapar(p.apelido) + '">' + escapar(socialNomeDe(p)) + "</a>" +
              '<span class="apelido">@' + escapar(p.apelido) + "</span></li>";
          }).join("") + "</ul>"
        : "") +
      (ocultos
        ? '<p class="social-membros-nota">' +
          (visiveis.length ? "E mais " : "") +
          socialPlural(ocultos, "leitor", "leitores") +
          " com o perfil fechado — participa da conversa, mas não abre a ficha pra ninguém. Direito de cada um.</p>"
        : "");
  }

  function socialDesenharMensagensGrupo(mensagens, primeira) {
    const area = $("#social-grupo-mensagens");
    if (!area) return;
    const assinatura = mensagens.map(m => m.id).join(",");
    if (assinatura === socialAssinaturaMsgs && !primeira) return;
    socialAssinaturaMsgs = assinatura;
    if (!mensagens.length) {
      area.innerHTML = '<div class="clube-vazio"><strong>A mesa está quieta por enquanto.</strong>' +
        "Ninguém escreveu ainda. Quem entra primeiro puxa o assunto: o que você anda lendo?</div>";
      return;
    }
    area.innerHTML = mensagens.map(m => {
      const minha = sessao && m.user_id === sessao.user.id;
      return '<article class="clube-mensagem">' +
        '<span class="clube-avatar" aria-hidden="true">' + escapar(socialInicial(m.nome)) + "</span>" +
        '<div class="clube-mensagem-corpo"><div class="clube-mensagem-cabeca">' +
        '<span class="quem">' + escapar(m.nome) + "</span>" +
        '<span class="quando">' + escapar(socialQuando(m.criado_em)) + "</span></div>" +
        '<p class="social-msg-texto">' + escapar(m.texto) + "</p>" +
        (minha
          ? '<div class="clube-acoes-item"><button type="button" class="clube-acao perigo" ' +
            'data-social-apagar-msg="' + escapar(m.id) + '">Apagar</button></div>'
          : "") +
        "</div></article>";
    }).join("");
    area.querySelectorAll("[data-social-apagar-msg]").forEach(botao =>
      botao.addEventListener("click", async () => {
        if (botao.dataset.confirmando !== "1") {
          botao.dataset.confirmando = "1";
          botao.classList.add("confirmando");
          botao.textContent = "Apagar mesmo?";
          return;
        }
        botao.disabled = true; botao.textContent = "Apagando…";
        try {
          await escreverBanco("grupo_mensagens?id=eq." + botao.dataset.socialApagarMsg,
            "DELETE", null, "return=minimal");
          socialAssinaturaMsgs = null;
          await socialCarregarGrupo(false);
        } catch {
          botao.disabled = false; botao.dataset.confirmando = "";
          botao.classList.remove("confirmando"); botao.textContent = "Apagar";
        }
      }));
    area.scrollTop = area.scrollHeight;
  }

  function socialDesenharFormGrupo() {
    const area = $("#social-grupo-form-area");
    if (!area || !socialGrupoAberto) return;
    if (area.dataset.estado === (sessao ? (socialGrupoAberto.souMembro ? "membro" : "fora") : "sem-conta")
        && area.innerHTML) return;
    area.dataset.estado = sessao ? (socialGrupoAberto.souMembro ? "membro" : "fora") : "sem-conta";
    if (!sessao) {
      area.innerHTML = '<div class="clube-form">' +
        conviteEntrarHTML("Pra escrever na conversa, entra na sua conta. Ler, todo mundo lê.") +
        "</div>";
      return;
    }
    if (!socialGrupoAberto.souMembro) {
      area.innerHTML = '<div class="clube-vazio"><strong>Você ainda não está neste grupo.</strong>' +
        "Entra no grupo pra escrever na conversa. Ler, você já está lendo.</div>";
      return;
    }
    area.innerHTML =
      '<form class="clube-form" id="social-form-msg">' +
      '<label class="sr-only" for="social-texto-msg">Sua mensagem pro grupo</label>' +
      '<textarea id="social-texto-msg" maxlength="1000" required ' +
      'placeholder="O que você anda lendo? Conta sem entregar o final…"></textarea>' +
      '<div class="clube-form-linha"><button type="submit" class="botao-principal">Mandar pra mesa</button>' +
      '<span class="social-status" id="social-msg-status" role="status"></span></div></form>';
    $("#social-form-msg").addEventListener("submit", async e => {
      e.preventDefault();
      const campo = $("#social-texto-msg");
      const texto = campo.value.trim();
      const status = $("#social-msg-status");
      if (!texto) return;
      const botao = e.target.querySelector('[type="submit"]');
      botao.disabled = true; botao.textContent = "Mandando…";
      try {
        await escreverBanco("grupo_mensagens", "POST", {
          grupo_id: socialGrupoAberto.dados.id,
          user_id: sessao.user.id,
          nome: await socialNomeAssinatura(),
          texto: texto.slice(0, 1000),
        }, "return=minimal");
        campo.value = "";
        socialAssinaturaMsgs = null;
        await socialCarregarGrupo(false);
      } catch {
        if (status) { status.className = "social-status erro";
          status.textContent = "Não consegui mandar agora. Sua mensagem continua aí, tenta de novo."; }
      } finally {
        botao.disabled = false; botao.textContent = "Mandar pra mesa";
      }
    });
  }

  /* ---------- #/leitor/<apelido> ---------- */
  async function socialDesenharLeitor(apelido) {
    const caixa = $("#conteudo-leitor");
    if (!caixa) return;
    caixa.innerHTML = '<div class="aviso aviso-carregando"><p class="grande">Pegando a ficha…</p>' +
      "<p>Um instante.</p></div>";
    let perfil = null;
    try {
      perfil = (await lerPublico("perfis_publicos?select=user_id,apelido,nome,bio," +
        "estante_publica,mostrar_lendo&apelido=eq." +
        encodeURIComponent(String(apelido || "").toLowerCase())))[0] || null;
    } catch {}
    if (rotaAtual !== "leitor") return;
    if (!perfil) {
      caixa.innerHTML = '<div class="social-vazio"><strong>Essa ficha não está aberta.</strong>' +
        "Ou o apelido não existe, ou a pessoa mantém o perfil fechado — aqui, perfil nasce " +
        'privado e só abre se o dono ligar. <a href="#/grupos">Vê quem já abriu a ficha</a>.</div>';
      return;
    }
    document.title = socialNomeDe(perfil) + " (@" + perfil.apelido + ") · UnLibrary";
    let contagens = { seguidores: 0, seguindo: 0 }, estante = [], listas = [], jaSigo = false;
    try {
      const [c, e, l] = await Promise.all([
        lerPublico("seguir_contagens?select=seguidores,seguindo&user_id=eq." + perfil.user_id),
        lerPublico("estante_publica_leitor?select=slug,estado,atualizado_em&user_id=eq." +
          perfil.user_id + "&order=atualizado_em.desc"),
        lerPublico("listas?select=id,titulo,descricao&user_id=eq." + perfil.user_id +
          "&publica=eq.true&order=atualizado_em.desc"),
      ]);
      if (c[0]) contagens = c[0];
      estante = e; listas = l;
    } catch {}
    if (sessao && sessao.user.id !== perfil.user_id) {
      try {
        jaSigo = (await lerAutenticado("seguir_leitores?select=seguido_id&seguidor_id=eq." +
          sessao.user.id + "&seguido_id=eq." + perfil.user_id)).length > 0;
      } catch {}
    }
    if (rotaAtual !== "leitor") return;
    const souEu = sessao && sessao.user.id === perfil.user_id;
    const lendo = estante.filter(e => e.estado === "lendo")
      .map(e => socialLivroPorSlug(e.slug)).filter(Boolean);
    const resto = estante.filter(e => e.estado !== "lendo");
    const blocosEstado = socialEstados.filter(estado => estado !== "lendo").map(estado => {
      const livros = resto.filter(e => e.estado === estado)
        .map(e => socialLivroPorSlug(e.slug)).filter(Boolean);
      if (!livros.length) return "";
      return '<section class="social-estado-bloco"><h2>' + socialRotulosEstado[estado] +
        '<span class="conta">' + socialPlural(livros.length, "livro", "livros") + "</span></h2>" +
        gradeHTML(livros) + "</section>";
    }).join("");
    const estanteHTML = perfil.estante_publica || perfil.mostrar_lendo
      ? (lendo.length
          ? '<div class="social-lendo"><img src="' + escapar(capaDe(lendo[0])) + '" alt="Capa de ' +
            escapar(lendo[0].titulo) + '"' +
            (lendo[0].capa_externa_url ? ' referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=\'' +
              escapar(capaLocalDe(lendo[0])) + '\'"' : "") + ">" +
            '<div><p class="rotulo">Lendo agora</p><h2><a href="#/livro/' +
            escapar(lendo[0].slug) + '">' + escapar(lendo[0].titulo) + "</a></h2>" +
            '<p class="autor">' + escapar(lendo[0].autor) +
            (lendo.length > 1 ? " · e mais " + socialPlural(lendo.length - 1, "livro", "livros") +
              " em andamento" : "") + "</p></div></div>"
          : "") +
        (blocosEstado || (lendo.length ? "" :
          '<div class="social-vazio"><strong>Estante aberta, mas ainda vazia por aqui.</strong>' +
          socialNomeDe(perfil) + " ligou a estante pública e ainda não guardou livro nela — " +
          "ou guardou e o catálogo ainda está carregando.</div>"))
      : '<div class="social-vazio"><strong>A estante desta ficha fica fechada.</strong>' +
        socialNomeDe(perfil) + " abriu o perfil, mas não a estante. Cada coisa é uma escolha: " +
        "perfil, estante e o que está lendo ligam e desligam separados.</div>";
    caixa.innerHTML =
      '<p class="migalha"><a href="#/grupos">Grupos e leitores</a> · @' + escapar(perfil.apelido) + "</p>" +
      '<section class="social-ficha"><p class="sobrelinha">Ficha do leitor</p>' +
      '<div class="social-ficha-topo"><span class="social-ficha-selo" aria-hidden="true">' +
      escapar(socialInicial(socialNomeDe(perfil))) + "</span><div>" +
      "<h1>" + escapar(socialNomeDe(perfil)) + "</h1>" +
      '<p class="apelido">@' + escapar(perfil.apelido) + "</p>" +
      (perfil.bio ? '<p class="bio">' + escapar(perfil.bio) + "</p>" : "") +
      "</div></div>" +
      '<dl class="social-ficha-dados">' +
      "<div><dt>Seguidores</dt><dd id=\"social-conta-seguidores\">" + contagens.seguidores + "</dd></div>" +
      "<div><dt>Segue</dt><dd>" + contagens.seguindo + "</dd></div>" +
      (perfil.estante_publica || perfil.mostrar_lendo
        ? "<div><dt>Na estante pública</dt><dd>" + estante.length + "</dd></div>" : "") +
      "</dl>" +
      '<div class="social-ficha-acoes">' +
      (souEu
        ? '<a class="botao-principal" href="#/conta">Editar minha ficha</a>' +
          '<span style="align-self:center;color:rgba(255,253,247,.8)">É você. Assim os outros te veem.</span>'
        : sessao
          ? '<button type="button" class="' + (jaSigo ? "botao-secundario" : "botao-principal") +
            '" id="social-seguir-botao" aria-pressed="' + jaSigo + '">' +
            (jaSigo ? "Seguindo ✓ — tocar pra deixar de seguir" : "Seguir " + escapar(socialNomeDe(perfil).split(" ")[0])) +
            "</button>"
          : '<a class="botao-principal" href="#/entrar">Entrar pra seguir</a>' +
            '<a class="botao-secundario" href="#/criar-conta">Criar conta</a>') +
      '<button type="button" class="botao-secundario" id="social-copiar-ficha">Copiar link da ficha</button>' +
      "</div>" +
      '<p class="social-status" id="social-leitor-status" role="status" style="color:#a8dcb8"></p>' +
      "</section>" +
      estanteHTML +
      (listas.length
        ? '<section class="social-secao"><p class="sobrelinha">Listas abertas</p>' +
          "<h2>Listas de <em>" + escapar(socialNomeDe(perfil).split(" ")[0]) + "</em></h2>" +
          '<div class="social-listas-leitor">' + listas.map(l =>
            '<a href="#/lista/' + escapar(l.id) + '"><strong>' + escapar(l.titulo) + "</strong>" +
            (l.descricao ? "<span>" + escapar(l.descricao) + "</span>" : "") + "</a>").join("") +
          "</div></section>"
        : "");
    const copiar = $("#social-copiar-ficha");
    if (copiar) copiar.addEventListener("click", async () => {
      const url = location.origin + location.pathname + "#/leitor/" + perfil.apelido;
      try { await navigator.clipboard.writeText(url); copiar.textContent = "Link copiado ✓"; }
      catch { copiar.textContent = url; }
      setTimeout(() => { copiar.textContent = "Copiar link da ficha"; }, 2600);
    });
    const botaoSeguir = $("#social-seguir-botao");
    if (botaoSeguir) botaoSeguir.addEventListener("click", async () => {
      const status = $("#social-leitor-status");
      botaoSeguir.disabled = true;
      try {
        if (jaSigo) {
          await escreverBanco("seguir_leitores?seguidor_id=eq." + sessao.user.id +
            "&seguido_id=eq." + perfil.user_id, "DELETE", null, "return=minimal");
          jaSigo = false;
          contagens.seguidores = Math.max(0, contagens.seguidores - 1);
          if (status) status.textContent = "Você deixou de seguir " + socialNomeDe(perfil) + ". Sem drama.";
        } else {
          await escreverBanco("seguir_leitores", "POST",
            { seguidor_id: sessao.user.id, seguido_id: perfil.user_id }, "return=minimal");
          jaSigo = true;
          contagens.seguidores += 1;
          if (status) status.textContent = "Seguindo. O que " + socialNomeDe(perfil).split(" ")[0] +
            " deixar público aparece na sua conta, em “Quem você segue”.";
        }
        const conta = $("#social-conta-seguidores");
        if (conta) conta.textContent = contagens.seguidores;
        botaoSeguir.className = jaSigo ? "botao-secundario" : "botao-principal";
        botaoSeguir.setAttribute("aria-pressed", String(jaSigo));
        botaoSeguir.textContent = jaSigo
          ? "Seguindo ✓ — tocar pra deixar de seguir"
          : "Seguir " + socialNomeDe(perfil).split(" ")[0];
      } catch {
        if (status) status.textContent = "Não consegui agora. Tenta de novo daqui a pouco.";
      } finally { botaoSeguir.disabled = false; }
    });
  }

  /* ---------- conta: perfil público + quem sigo + meus grupos ---------- */
  const socialApelidoValido = a => /^[a-z0-9][a-z0-9_.-]{2,29}$/.test(a);
  function socialSugerirApelido(nome) {
    const base = semAcento(nome).replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 24);
    return base.length >= 3 ? base : "";
  }

  async function socialInjetarConta() {
    if (!sessao || rotaAtual !== "conta") return;
    const detalhes = document.querySelector(".conta-detalhes");
    if (!detalhes || detalhes.querySelector("#social-bloco-conta")) return;
    const bloco = document.createElement("div");
    bloco.className = "conta-bloco";
    bloco.id = "social-bloco-conta";
    bloco.innerHTML = "<h2>Seu perfil de leitor</h2><p class=\"social-conta-nota\">Carregando sua ficha…</p>";
    const ritmo = [...detalhes.querySelectorAll(".conta-bloco")]
      .find(b => b.querySelector("#habito-conta"));
    if (ritmo) detalhes.insertBefore(bloco, ritmo); else detalhes.appendChild(bloco);
    const meu = await socialBuscarMeuPerfil(true);
    if (rotaAtual !== "conta" || !document.body.contains(bloco)) return;
    let nomeConta = "";
    try { nomeConta = (await nomeAutorAtual()) || ""; } catch {}
    const apelidoInicial = meu ? meu.apelido : socialSugerirApelido(nomeConta);
    bloco.innerHTML =
      "<h2>Seu perfil de leitor</h2>" +
      '<p class="social-conta-nota">Sua ficha nasce <strong>fechada</strong> e continua assim até você ligar. ' +
      "Ligando, outros leitores veem seu nome, apelido e bio — <strong>seu email nunca aparece</strong>, " +
      "pra ninguém. Estante e o que você está lendo são escolhas separadas, e desligar qualquer " +
      "uma some na hora.</p>" +
      '<form id="social-form-perfil">' +
      '<label class="social-campo">Apelido da ficha' +
      '<input name="apelido" value="' + escapar(apelidoInicial) + '" maxlength="30" ' +
      'autocomplete="off" spellcheck="false" placeholder="ex.: marina-le">' +
      '<span class="dica">Letras minúsculas, números, ponto, hífen ou underline, de 3 a 30. ' +
      "Seu endereço fica <code>unlib.vercel.app/#/leitor/<span id=\"social-apelido-previa\">" +
      escapar(apelidoInicial || "seu-apelido") + "</span></code></span></label>" +
      '<label class="social-campo">Bio curta <span style="font-weight:500;color:var(--texto-suave)">(opcional)</span>' +
      '<textarea name="bio" maxlength="280" placeholder="O que você anda lendo, relendo, procurando…">' +
      escapar(meu && meu.bio ? meu.bio : "") + "</textarea>" +
      '<span class="dica"><span id="social-bio-conta">' +
      ((meu && meu.bio) ? meu.bio.length : 0) + "</span> de 280 caracteres</span></label>" +
      '<div class="social-interruptores">' +
      '<label class="social-interruptor"><input type="checkbox" name="perfil_publico"' +
      (meu && meu.perfil_publico ? " checked" : "") + ">" +
      '<span><span class="rotulo">Ficha pública</span>' +
      '<span class="explica">Nome, apelido e bio visíveis pra qualquer pessoa, e outros leitores podem te seguir. Desligou, a ficha some na hora.</span></span></label>' +
      '<label class="social-interruptor"><input type="checkbox" name="estante_publica"' +
      (meu && meu.estante_publica ? " checked" : "") + ">" +
      '<span><span class="rotulo">Estante pública</span>' +
      '<span class="explica">Quem abrir sua ficha vê os livros que você guardou, já leu e quer ler. Só vale com a ficha pública ligada.</span></span></label>' +
      '<label class="social-interruptor"><input type="checkbox" name="mostrar_lendo"' +
      (meu && meu.mostrar_lendo ? " checked" : "") + ">" +
      '<span><span class="rotulo">Mostrar o que estou lendo</span>' +
      '<span class="explica">O livro em andamento aparece na sua ficha e pra quem te segue. Desligou, some na hora.</span></span></label>' +
      "</div>" +
      '<div class="social-conta-acoes">' +
      '<button type="submit" class="botao-principal">Salvar minha ficha</button>' +
      (meu && meu.perfil_publico
        ? '<a class="botao-secundario" href="#/leitor/' + escapar(meu.apelido) + '">Ver minha ficha</a>' : "") +
      "</div>" +
      '<p class="social-status" id="social-conta-status" role="status"></p></form>' +
      '<div id="social-quem-sigo"></div><div id="social-meus-grupos"></div>';
    const form = bloco.querySelector("#social-form-perfil");
    const campoApelido = form.querySelector('[name="apelido"]');
    const campoBio = form.querySelector('[name="bio"]');
    const status = bloco.querySelector("#social-conta-status");
    campoApelido.addEventListener("input", () => {
      campoApelido.value = campoApelido.value.toLowerCase().replace(/\s+/g, "-");
      bloco.querySelector("#social-apelido-previa").textContent =
        campoApelido.value || "seu-apelido";
    });
    campoBio.addEventListener("input", () => {
      bloco.querySelector("#social-bio-conta").textContent = campoBio.value.length;
    });
    async function socialSalvarPerfilPublico(mensagem) {
      const apelido = campoApelido.value.trim().toLowerCase();
      if (!socialApelidoValido(apelido)) {
        status.className = "social-status erro";
        status.textContent = "O apelido precisa de 3 a 30 caracteres: letras minúsculas, números, ponto, hífen ou underline, começando por letra ou número.";
        campoApelido.focus();
        return false;
      }
      const corpo = {
        user_id: sessao.user.id,
        apelido,
        nome: nomeConta ? nomeConta.slice(0, 80) : null,
        bio: campoBio.value.trim() ? campoBio.value.trim().slice(0, 280) : null,
        perfil_publico: form.querySelector('[name="perfil_publico"]').checked,
        estante_publica: form.querySelector('[name="estante_publica"]').checked,
        mostrar_lendo: form.querySelector('[name="mostrar_lendo"]').checked,
        atualizado_em: new Date().toISOString(),
      };
      try {
        await escreverBanco("perfis_publicos?on_conflict=user_id", "POST", corpo,
          "resolution=merge-duplicates,return=representation");
        socialMeuPerfil = corpo;
        status.className = "social-status";
        status.textContent = mensagem || (corpo.perfil_publico
          ? "Ficha salva e pública: unlib.vercel.app/#/leitor/" + apelido
          : "Ficha salva e fechada. Ninguém vê, ninguém segue.");
        return true;
      } catch (erro) {
        status.className = "social-status erro";
        status.textContent = erro && erro.codigo === "23505"
          ? "Esse apelido já é de outro leitor. Escolhe outro, vai que o próximo é o seu."
          : "Não consegui salvar agora. Tenta de novo daqui a pouco.";
        return false;
      }
    }
    form.addEventListener("submit", async e => {
      e.preventDefault();
      const botao = form.querySelector('[type="submit"]');
      botao.disabled = true; botao.textContent = "Salvando…";
      const ok = await socialSalvarPerfilPublico();
      botao.disabled = false; botao.textContent = "Salvar minha ficha";
      if (ok && socialMeuPerfil && socialMeuPerfil.perfil_publico &&
          !form.querySelector('a[href^="#/leitor/"]')) {
        const ver = document.createElement("a");
        ver.className = "botao-secundario";
        ver.href = "#/leitor/" + socialMeuPerfil.apelido;
        ver.textContent = "Ver minha ficha";
        form.querySelector(".social-conta-acoes").appendChild(ver);
      }
    });
    /* Desligar some na hora: interruptor salva sozinho quando a ficha já existe. */
    form.querySelectorAll('.social-interruptor input').forEach(interruptor =>
      interruptor.addEventListener("change", async () => {
        if (!socialMeuPerfil) {
          status.className = "social-status";
          status.textContent = "Escolhe o apelido e salva a ficha primeiro — depois os interruptores valem na hora.";
          return;
        }
        const rotulos = { perfil_publico: "Ficha pública", estante_publica: "Estante pública",
          mostrar_lendo: "Mostrar o que estou lendo" };
        await socialSalvarPerfilPublico(rotulos[interruptor.name] +
          (interruptor.checked ? " ligada. Já está valendo." : " desligada. Já sumiu."));
      }));
    socialDesenharQuemSigo(bloco);
    socialDesenharMeusGrupos(bloco);
  }
  async function socialDesenharQuemSigo(bloco) {
    const area = bloco.querySelector("#social-quem-sigo");
    if (!area || !sessao) return;
    let seguidos = [];
    try {
      const linhas = await lerAutenticado(
        "seguir_leitores?select=seguido_id&seguidor_id=eq." + sessao.user.id);
      if (linhas.length) {
        const ids = linhas.map(l => l.seguido_id);
        const [perfis, estantes] = await Promise.all([
          lerPublico("perfis_publicos?select=user_id,apelido,nome&user_id=in.(" + ids.join(",") + ")"),
          lerPublico("estante_publica_leitor?select=user_id,slug,estado&estado=eq.lendo&user_id=in.(" +
            ids.join(",") + ")&order=atualizado_em.desc"),
        ]);
        seguidos = perfis.map(p => ({
          perfil: p,
          lendo: estantes.filter(e => e.user_id === p.user_id)
            .map(e => socialLivroPorSlug(e.slug)).filter(Boolean)[0] || null,
        }));
      }
    } catch {}
    if (!document.body.contains(area)) return;
    area.innerHTML =
      '<h3 style="font-size:24px;margin:36px 0 8px">Quem você segue</h3>' +
      (seguidos.length
        ? '<p class="social-conta-nota" style="margin-bottom:16px">Só aparece aqui o que cada pessoa deixou público.</p>' +
          '<div class="social-seguindo-lista">' + seguidos.map(({ perfil, lendo }) =>
            '<div class="social-seguindo-item">' +
            (lendo ? '<img src="' + escapar(capaDe(lendo)) + '" alt="" loading="lazy"' +
              (lendo.capa_externa_url ? ' referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=\'' +
                escapar(capaLocalDe(lendo)) + '\'"' : "") + ">"
              : '<span class="social-avatar" aria-hidden="true">' +
                escapar(socialInicial(socialNomeDe(perfil))) + "</span>") +
            '<div class="quem"><div class="nome"><a href="#/leitor/' + escapar(perfil.apelido) + '">' +
            escapar(socialNomeDe(perfil)) + '</a> <span style="font-family:\'IBM Plex Mono\',monospace;' +
            'font-size:12px;color:var(--verde);font-weight:500">@' + escapar(perfil.apelido) + "</span></div>" +
            '<div class="lendo-agora">' + (lendo
              ? 'Lendo <a href="#/livro/' + escapar(lendo.slug) + '">' + escapar(lendo.titulo) + "</a>"
              : "Não está mostrando o que está lendo agora.") + "</div></div></div>").join("") + "</div>"
        : '<p class="social-conta-nota">Você ainda não segue ninguém. ' +
          '<a href="#/grupos" style="color:var(--verde);font-weight:800">Vê quem já abriu a ficha</a> ' +
          "e segue quem lê parecido com você.</p>");
  }

  async function socialDesenharMeusGrupos(bloco) {
    const area = bloco.querySelector("#social-meus-grupos");
    if (!area || !sessao) return;
    let grupos = [];
    try {
      const membros = await lerAutenticado(
        "grupo_membros?select=grupo_id&user_id=eq." + sessao.user.id);
      if (membros.length)
        grupos = await lerPublico("grupos?select=slug,nome&id=in.(" +
          membros.map(m => m.grupo_id).join(",") + ")&order=nome.asc");
    } catch {}
    if (!document.body.contains(area)) return;
    area.innerHTML =
      '<h3 style="font-size:24px;margin:36px 0 8px">Seus grupos</h3>' +
      (grupos.length
        ? '<div class="social-meus-grupos">' + grupos.map(g =>
            '<a href="#/grupo/' + escapar(g.slug) + '">' + escapar(g.nome) + "</a>").join("") + "</div>"
        : '<p class="social-conta-nota">Você ainda não sentou em nenhuma mesa. ' +
          '<a href="#/grupos" style="color:var(--verde);font-weight:800">Escolhe um grupo por gênero</a> ' +
          "e entra na conversa.</p>");
  }

  /* ---------- rotas ---------- */
  function socialAplicarRota() {
    const partes = location.hash.replace(/^#\/?/, "").split("/");
    const rota = partes[0] || "";
    if (!["leitor", "grupos", "grupo"].includes(rota)) {
      if (socialRelogioGrupo) { clearInterval(socialRelogioGrupo); socialRelogioGrupo = null; }
      socialGrupoAberto = null;
      return false;
    }
    rotaAtual = rota;
    document.querySelectorAll(".pagina").forEach(p =>
      p.classList.toggle("ativa", p.id === "pagina-" + rota));
    document.querySelectorAll("[data-rota]").forEach(a =>
      a.setAttribute("aria-current",
        a.dataset.rota === (rota === "grupo" ? "grupos" : rota) ? "page" : "false"));
    window.scrollTo({ top: 0 });
    if (socialRelogioGrupo) { clearInterval(socialRelogioGrupo); socialRelogioGrupo = null; }
    if (rota === "grupos") {
      document.title = "Grupos de leitura · UnLibrary";
      socialDesenharGrupos();
    } else if (rota === "grupo") {
      socialDesenharGrupo(decodeURIComponent(partes[1] || ""));
      socialRelogioGrupo = setInterval(() => {
        if (rotaAtual === "grupo" && !document.hidden) socialCarregarGrupo(false);
      }, 8000);
    } else {
      socialDesenharLeitor(decodeURIComponent(partes[1] || ""));
    }
    return true;
  }
  window.addEventListener("hashchange", socialAplicarRota);

  const socialDesenharContaAntes = desenharConta;
  desenharConta = async function () {
    await socialDesenharContaAntes();
    socialInjetarConta();
  };
  const socialDesenharTudoAntes = desenharTudo;
  let socialCatalogoVisto = false;
  desenharTudo = function () {
    socialDesenharTudoAntes();
    if (!socialCatalogoVisto && CATALOGO.length) {
      socialCatalogoVisto = true;
      if (rotaAtual === "grupos") socialDesenharGrupos();
      else if (rotaAtual === "grupo" && socialGrupoAberto)
        socialDesenharGrupo(socialGrupoAberto.dados.slug);
      else if (rotaAtual === "leitor")
        socialDesenharLeitor(decodeURIComponent(
          location.hash.replace(/^#\/?leitor\//, "")));
    }
  };
  queueMicrotask(socialAplicarRota);
})();
