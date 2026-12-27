// Conta Kindle conectada — progresso real de leitura na estante.
// Biblioteca: kindle-api-ts (MIT, nao oficial). Roda so no servidor.
// A credencial da Amazon (refresh token + chave do dispositivo virtual)
// fica cifrada com AES-256-GCM; a chave vive em KINDLE_CRED_KEY, fora do
// banco. Nada disso chega ao navegador, a log ou a mensagem de erro.
// Interruptor: KINDLE_CONTA_ATIVO=false desliga tudo sem quebrar o site.
// O envio de livros pro Kindle nao passa por aqui e nao muda.

import crypto from "node:crypto";
import { listarBibliotecaCompleta } from "./_kindle-biblioteca.js";

const SUPA_URL = process.env.SUPABASE_URL || "https://ysfpkfqoxuzykftohzpg.supabase.co";
const SUPA_ANON = "sb_publishable_dX50EJ1g8dDOIUnXpt5ZMQ_GOrvXbIQ"; // publishable, a mesma do front
const SITE = process.env.SITE_URL || "https://unlib.vercel.app";

function ativo() { return process.env.KINDLE_CONTA_ATIVO !== "false"; }
function chaveCifra() {
  const bruto = process.env.KINDLE_CRED_KEY || "";
  const chave = Buffer.from(bruto, "base64");
  if (chave.length !== 32) throw new Error("KINDLE_CRED_KEY ausente ou invalida");
  return chave;
}
function cifrar(texto, usuarioId) {
  const iv = crypto.randomBytes(12);
  const cifra = crypto.createCipheriv("aes-256-gcm", chaveCifra(), iv);
  cifra.setAAD(Buffer.from(String(usuarioId)));
  const dados = Buffer.concat([cifra.update(texto, "utf8"), cifra.final()]);
  return Buffer.concat([iv, cifra.getAuthTag(), dados]).toString("base64url");
}
function decifrar(pacote, usuarioId) {
  const buf = Buffer.from(String(pacote), "base64url");
  const decifra = crypto.createDecipheriv("aes-256-gcm", chaveCifra(), buf.subarray(0, 12));
  decifra.setAAD(Buffer.from(String(usuarioId)));
  decifra.setAuthTag(buf.subarray(12, 28));
  return Buffer.concat([decifra.update(buf.subarray(28)), decifra.final()]).toString("utf8");
}

async function supa(caminho, opcoes = {}) {
  const servico = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!servico) throw new Error("SUPABASE_SERVICE_ROLE_KEY ausente");
  const r = await fetch(SUPA_URL + caminho, {
    signal: AbortSignal.timeout(15000),
    ...opcoes,
    headers: {
      apikey: servico,
      Authorization: "Bearer " + servico,
      "Content-Type": "application/json",
      ...(opcoes.headers || {}),
    },
  });
  const texto = await r.text();
  let dados = null;
  try { dados = texto ? JSON.parse(texto) : null; } catch { dados = null; }
  if (!r.ok) {
    const err = new Error("supabase " + r.status + (dados && dados.code ? " " + dados.code : ""));
    err.kind = "guardar";
    err.status = r.status;
    throw err;
  }
  return dados;
}
const supaGet = caminho => supa(caminho);
const supaPost = (caminho, corpo, prefer) => supa(caminho, {
  method: "POST",
  headers: { Prefer: prefer || "resolution=merge-duplicates,return=minimal" },
  body: JSON.stringify(corpo),
});
const supaDelete = caminho => supa(caminho, { method: "DELETE", headers: { Prefer: "return=minimal" } });

// A kindle-api-ts 0.2.0 nao traz a loja do Brasil na tabela de locales
// (fr, com, co.uk, de, it, es, ca, com.au, in, co.jp). Todas as funcoes
// dela leem KINDLE_LOCALES[locale] na hora da chamada, entao a gente
// registra a loja brasileira aqui, do nosso lado, com os dados publicos
// dela: dominio com.br, marketplaceId retail do Brasil e o assoc_handle
// brflex que a propria pagina de login da amazon.com.br usa. Com isso
// login, register, websiteCookies, library e landingUrlOf passam a
// falar com www.amazon.com.br e api.amazon.com.br.
const LOCALE_BRASIL = "com.br";
const CONFIG_BRASIL = {
  domain: "com.br",
  marketplaceId: "A2Q3Y263D00KWC",
  countryCode: "br",
  assocHandle: "brflex",
};
function garantirLocaleBrasil(lib) {
  if (lib && lib.KINDLE_LOCALES && !lib.KINDLE_LOCALES[LOCALE_BRASIL]) {
    lib.KINDLE_LOCALES[LOCALE_BRASIL] = { ...CONFIG_BRASIL };
  }
  return lib;
}
async function kindle() {
  return garantirLocaleBrasil(await import("kindle-api-ts"));
}
// Teto de tempo pra chamada da kindle-api-ts, que nao aceita signal:
// sem isso uma resposta travada segura a funcao ate o limite da
// Vercel e a pessoa ve erro generico sem motivo.
function comTeto(promessa, ms, etapa) {
  let relogio;
  return Promise.race([
    promessa,
    new Promise((_, rejeita) => {
      relogio = setTimeout(() => {
        const err = new Error("tempo esgotado em " + etapa);
        err.name = "TimeoutError"; err.etapa = etapa;
        rejeita(err);
      }, ms);
    }),
  ]).finally(() => clearTimeout(relogio));
}
function localeBrasil(lib) {
  garantirLocaleBrasil(lib);
  return lib && lib.KINDLE_LOCALES && lib.KINDLE_LOCALES[LOCALE_BRASIL]
    ? LOCALE_BRASIL
    : null;
}
function tipoDoErro(err) {
  const tipo = err && err.kind;
  const status = err && err.status;
  if (status === 429 || status === 503) return "protecao";
  if (status === 401 || status === 403 || tipo === "cookie-exchange") return "sessao";
  if (tipo === "csrf-missing") return "pagina-incompleta";
  if (tipo === "unexpected-shape") return "mudanca-amazon";
  if (err && (err.name === "TimeoutError" || err.name === "AbortError")) return "demora";
  if (tipo === "guardar") return "guardar";
  if (tipo === "registration") return "registro";
  return "outro";
}
function erroAmigavel(err) {
  const tipo = err && err.kind;
  const status = err && err.status;
  if (tipo === "registration") return "A Amazon não aceitou concluir a conexão. Confere se você copiou o endereço inteiro da página final e tenta de novo.";
  if (status === 429 || status === 503)
    return "A Amazon pediu uma pausa nas consultas agora (proteção dela contra excesso de pedidos). A gente tenta de novo sozinho daqui a pouco; seu progresso guardado continua aqui.";
  if (status === 401 || status === 403 || tipo === "cookie-exchange")
    return "A Amazon recusou a sessão guardada. Desconecta e conecta de novo pra renovar; seu progresso guardado continua aqui.";
  if (tipo === "csrf-missing") return "A Amazon entregou uma página incompleta agora. A gente tenta de novo sozinho daqui a pouco; seu progresso guardado continua aqui.";
  if (tipo === "unexpected-shape") return "A Amazon mudou alguma coisa do lado dela e a leitura do progresso falhou desta vez. Seu progresso guardado continua aqui.";
  if (err && (err.name === "TimeoutError" || err.name === "AbortError"))
    return "A Amazon demorou demais pra responder agora. A gente tenta de novo sozinho daqui a pouco; nada do que você já tem aqui se perde.";
  if (tipo === "guardar") return "A gente leu seu progresso no Kindle, mas não conseguiu guardar o resultado aqui agora. Nada se perdeu: a próxima sincronização traz tudo de novo.";
  if (tipo === "http") return "A Amazon não respondeu direito agora. A gente tenta de novo sozinho daqui a pouco; seu progresso guardado continua aqui.";
  return "Não deu pra falar com a Amazon agora. A gente tenta de novo sozinho daqui a pouco; nada do que você já tem aqui se perde.";
}
function registrarErro(acao, err) {
  console.error("kindle-conta", acao,
    (err && err.kind) || (err && err.name) || "erro",
    (err && err.status) || "", (err && err.etapa) || "",
    String((err && err.message) || "").slice(0, 160));
}

async function lerCorpo(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") { try { return JSON.parse(req.body); } catch { return {}; } }
  const partes = [];
  for await (const parte of req) partes.push(parte);
  try { return JSON.parse(Buffer.concat(partes).toString("utf8") || "{}"); } catch { return {}; }
}
async function usuarioDoToken(req) {
  const token = String(req.headers.authorization || "").replace(/^Bearer\s+/i, "");
  if (!token) return null;
  const r = await fetch(SUPA_URL + "/auth/v1/user", {
    headers: { apikey: SUPA_ANON, Authorization: "Bearer " + token },
    signal: AbortSignal.timeout(10000),
  }).catch(() => null);
  if (!r) return null;
  if (!r.ok) return null;
  const usuario = await r.json().catch(() => null);
  return usuario && usuario.id ? usuario : null;
}

function normalizar(texto) {
  return String(texto || "")
    .normalize("NFD").replace(/[̀-ͯ]/g, "")
    .toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}
async function catalogo() {
  const r = await fetch(SITE + "/catalogo-leve.json", { signal: AbortSignal.timeout(10000) });
  if (!r.ok) return [];
  const dados = await r.json().catch(() => []);
  return Array.isArray(dados) ? dados : (dados.livros || []);
}
function casarComAcervo(titulo, livros, porTitulo) {
  const chave = normalizar(titulo.title);
  const candidatos = porTitulo.get(chave) || [];
  if (!candidatos.length) return null;
  if (candidatos.length === 1) return candidatos[0];
  const autores = normalizar((titulo.authors || []).join(" "));
  return candidatos.find(l => {
    const partes = normalizar(l.autor).split(" ").filter(p => p.length > 2);
    return partes.some(p => autores.includes(p));
  }) || null;
}
function pctEstimado(posicao, livro) {
  if (!posicao || posicao <= 0) return null;
  // A Amazon entrega a posicao nas unidades internas do livro, sem o
  // tamanho total. Estimativa calibrada pelo tempo de leitura do nosso
  // catalogo (~190 palavras/min, ~6 caracteres por palavra). Exibida
  // sempre como aproximada; READ e a unica verdade de 100%.
  const minutos = Math.max(20, Number(livro && livro.tempo_leitura_min) || 300);
  const totalEstimado = minutos * 1150;
  return Math.min(99, Math.max(1, Math.round((posicao / totalEstimado) * 100)));
}

// Posicao: comprado vai pela biblioteca (sidecar EBOK). Importado
// tenta o sidecar como PDOC, assinado do nosso lado com a mesma
// credencial guardada; se a Amazon nao entregar, fica sem posicao
// e a tela diz isso sem fingir percentual.
async function posicaoSidecar(credenciais, asin, tipo) {
  const url = new URL("https://cde-ta-g7g.amazon.com/FionaCDEServiceEngine/sidecar");
  url.search = new URLSearchParams({ type: tipo, key: asin }).toString();
  const bruto = credenciais.devicePrivateKey;
  const chave = bruto.includes("BEGIN")
    ? crypto.createPrivateKey(bruto)
    : crypto.createPrivateKey({ key: Buffer.from(bruto, "base64"), format: "der", type: "pkcs8" });
  const tempo = new Date().toISOString();
  const assinatura = crypto.createSign("RSA-SHA256")
    .update(["GET", url.pathname + url.search, tempo, "", credenciais.adpToken].join("\n"))
    .sign(chave, "base64");
  const r = await fetch(url, {
    headers: {
      "x-adp-token": credenciais.adpToken,
      "x-adp-alg": "SHA256withRSA:1.0",
      "x-adp-signature": assinatura + ":" + tempo,
    },
    signal: AbortSignal.timeout(10000),
  });
  if (!r.ok) return undefined;
  const dados = Buffer.from(await r.arrayBuffer());
  if (dados.length < 82) return undefined;
  const registro = dados.readUInt32BE(78);
  if (dados.length < registro + 16) return undefined;
  if (dados.toString("latin1", registro, registro + 4) !== "BPAR") return undefined;
  const posicao = dados.readUInt32BE(registro + 12);
  return posicao === 4294967295 ? undefined : posicao;
}
async function posicaoDeLeitura(lib, credenciais, linha) {
  if (linha._importado) {
    const pdoc = await posicaoSidecar(credenciais, linha.asin, "PDOC").catch(() => undefined);
    if (typeof pdoc === "number" && pdoc > 0) return pdoc;
  }
  return comTeto(lib.readingPosition(credenciais, linha.asin), 12000, "posicao");
}

async function sincronizarUsuario(usuarioId) {
  try {
    return await sincronizarUsuarioInterno(usuarioId);
  } catch (err) {
    registrarErro("sincronizar", err);
    await supa("/rest/v1/kindle_conexoes?user_id=eq." + usuarioId, {
      method: "PATCH", headers: { Prefer: "return=minimal" },
      body: JSON.stringify({ ultimo_erro: erroAmigavel(err), ultimo_erro_tipo: tipoDoErro(err) }),
    }).catch(() => {});
    throw err;
  }
}
async function sincronizarUsuarioInterno(usuarioId) {
  const conexoes = await supaGet("/rest/v1/kindle_conexoes?select=*&user_id=eq." + usuarioId);
  const conexao = conexoes && conexoes[0];
  if (!conexao) return { conectado: false };
  const lib = await kindle();
  const credenciais = JSON.parse(decifrar(conexao.credencial_cifrada, usuarioId));
  // Marca a tentativa antes de falar com a Amazon: e ela que segura o
  // ritmo das sincronizacoes automaticas quando uma falha. Antes o
  // freio olhava so a ultima que deu certo, entao conta recem-conectada
  // ou com erro tentava de novo a cada abertura e a Amazon bloqueava.
  await supa("/rest/v1/kindle_conexoes?user_id=eq." + usuarioId, {
    method: "PATCH", headers: { Prefer: "return=minimal" },
    body: JSON.stringify({ ultima_tentativa: new Date().toISOString() }),
  }).catch(() => {});
  let titulos, importados = 0;
  try {
    // Comprados E importados: a library() da kindle-api-ts so pede
    // Ebook/booksAll e deixava documento pessoal de fora.
    const listagem = await listarBibliotecaCompleta(lib, credenciais);
    titulos = listagem.titulos;
    importados = listagem.importados;
  } catch (err) {
    throw err; // quem grava ultimo_erro e o sincronizarUsuario, pra toda etapa
  }
  // Mesmo ASIN duas vezes no lote derruba o upsert inteiro
  // (ON CONFLICT nao pode afetar a mesma linha duas vezes).
  const asinsVistos = new Set();
  titulos = (Array.isArray(titulos) ? titulos : []).filter(t => {
    const asin = String((t && t.asin) || "");
    if (!asin || asinsVistos.has(asin)) return false;
    asinsVistos.add(asin);
    return true;
  }).slice(0, 2000);
  const livros = await catalogo();
  const porTitulo = new Map();
  for (const livro of livros) {
    const chave = normalizar(livro.titulo);
    if (!porTitulo.has(chave)) porTitulo.set(chave, []);
    porTitulo.get(chave).push(livro);
  }
  const agora = new Date().toISOString();
  const linhas = titulos.map(t => {
    const casado = casarComAcervo(t, livros, porTitulo);
    return {
      user_id: usuarioId,
      asin: String(t.asin || "").slice(0, 40),
      titulo: String(t.title || "Sem título").slice(0, 500),
      autores: (t.authors || []).join(", ").slice(0, 500) || null,
      capa_url: typeof (t.coverUrl || t.cover) === "string" && /^https:\/\//.test(t.coverUrl || t.cover)
        ? (t.coverUrl || t.cover).slice(0, 1000) : null,
      read_status: t.readStatus === "READ" ? "READ" : "UNKNOWN",
      origin_type: t.originType ? String(t.originType).slice(0, 80) : null,
      category: t.category ? String(t.category).slice(0, 80) : null,
      adquirido_em: t.acquiredAt && !Number.isNaN(Date.parse(t.acquiredAt)) ? new Date(t.acquiredAt).toISOString() : null,
      slug_unlibrary: casado ? casado.slug : null,
      // posicao/pct em TODA linha, nem que nulos: o PostgREST recusa
      // lote com chaves diferentes entre objetos (PGRST102) e era isso
      // que derrubava a sincronizacao inteira sem gravar titulo nenhum.
      posicao: null,
      pct_estimado: null,
      atualizado_em: agora,
      _livro: casado,
      _importado: !!t.importado,
    };
  }).filter(l => l.asin);

  // Posicao de leitura so dos casados com o acervo, com teto e paralelismo curto.
  const casados = linhas.filter(l => l.slug_unlibrary).slice(0, 80);
  let indice = 0;
  async function trabalhador() {
    while (indice < casados.length) {
      const linha = casados[indice++];
      try {
        let relogio;
        const posicao = await Promise.race([
          posicaoDeLeitura(lib, credenciais, linha),
          new Promise((_, rejeita) => { relogio = setTimeout(() => rejeita(new Error("tempo")), 12000); }),
        ]).finally(() => clearTimeout(relogio));
        if (typeof posicao === "number" && posicao > 0) {
          linha.posicao = posicao;
          linha.pct_estimado = linha.read_status === "READ" ? 100 : pctEstimado(posicao, linha._livro);
        } else if (linha.read_status === "READ") {
          linha.pct_estimado = 100;
        }
      } catch { /* posicao e bonus: falhar nela nao derruba a sincronizacao */ }
    }
  }
  await Promise.all([trabalhador(), trabalhador(), trabalhador(), trabalhador(), trabalhador()]);

  // Regra da casa: nada da biblioteca da Amazon fica guardado nem
  // aparece — so o progresso dos livros que casam com o acervo
  // UnLibrary. O resto e descartado aqui e apagado do banco.
  const paraGravar = linhas
    .filter(l => l.slug_unlibrary)
    .map(({ _livro, _importado, ...resto }) => resto);
  for (let i = 0; i < paraGravar.length; i += 200) {
    await supaPost("/rest/v1/kindle_biblioteca?on_conflict=user_id,asin", paraGravar.slice(i, i + 200));
  }
  if (paraGravar.length) {
    const asins = paraGravar.map(l => '"' + l.asin.replace(/"/g, "") + '"').join(",");
    await supaDelete("/rest/v1/kindle_biblioteca?user_id=eq." + usuarioId + "&asin=not.in.(" + asins + ")").catch(() => {});
  } else {
    await supaDelete("/rest/v1/kindle_biblioteca?user_id=eq." + usuarioId).catch(() => {});
  }

  // Progresso na estante: nunca diminui o que a pessoa marcou a mao.
  const estante = await supaGet("/rest/v1/estante_usuario?select=slug,estado,progresso&user_id=eq." + usuarioId) || [];
  const naEstante = new Map(estante.map(e => [e.slug, e]));
  const subirEstante = [];
  const concluidas = [];
  for (const linha of casados) {
    const atual = naEstante.get(linha.slug_unlibrary);
    const lido = linha.read_status === "READ";
    const pct = lido ? 100 : linha.pct_estimado;
    if (!lido && !pct) continue;
    if (atual && atual.estado === "lido") continue;
    if (atual && !lido && (atual.progresso || 0) >= pct) continue;
    subirEstante.push({
      user_id: usuarioId,
      slug: linha.slug_unlibrary,
      estado: lido ? "lido" : "lendo",
      progresso: pct,
      atualizado_em: agora,
    });
    if (lido) concluidas.push({ user_id: usuarioId, slug: linha.slug_unlibrary, concluido_em: agora });
  }
  // Comprado + importado do mesmo livro casam com o mesmo slug:
  // um lote com slug repetido derruba o upsert inteiro. Fica o maior
  // progresso (lido ganha de lendo).
  const estantePorSlug = new Map();
  for (const e of subirEstante) {
    const antes = estantePorSlug.get(e.slug);
    if (!antes || e.progresso > antes.progresso) estantePorSlug.set(e.slug, e);
  }
  const subirEstanteFinal = [...estantePorSlug.values()];
  const concluidasFinal = [...new Map(concluidas.map(c => [c.slug, c])).values()];
  if (subirEstanteFinal.length)
    await supaPost("/rest/v1/estante_usuario?on_conflict=user_id,slug", subirEstanteFinal);
  if (concluidasFinal.length)
    await supaPost("/rest/v1/leituras_concluidas?on_conflict=user_id,slug", concluidasFinal,
      "resolution=ignore-duplicates,return=minimal");

  await supa("/rest/v1/kindle_conexoes?user_id=eq." + usuarioId, {
    method: "PATCH", headers: { Prefer: "return=minimal" },
    body: JSON.stringify({ ultima_sync: agora, ultimo_erro: null, ultimo_erro_tipo: null }),
  });
  return {
    conectado: true,
    ultimaSync: agora,
    total: paraGravar.length,
    importados,
    casados: casados.length,
    progressoAtualizado: subirEstanteFinal.map(e => ({ slug: e.slug, estado: e.estado, progresso: e.progresso })),
  };
}

function janelaEm(conexao, janelaMs) {
  const ultima = Math.max(
    Date.parse(conexao.ultima_sync || "") || 0,
    Date.parse(conexao.ultima_tentativa || "") || 0);
  if (!ultima) return null;
  const quando = ultima + janelaMs;
  return quando > Date.now() ? new Date(quando).toISOString() : null;
}
// Freio conforme o motivo: protecao da Amazon pede pausa longa,
// sessao recusada nao se resolve tentando de novo (so reconectando),
// demora/pagina incompleta espera mais que o ritmo normal.
function janelaAutomaticaMs(conexao) {
  if (!conexao.ultimo_erro) return 10 * 60 * 1000;
  if (conexao.ultimo_erro_tipo === "protecao") return 2 * 60 * 60 * 1000;
  if (conexao.ultimo_erro_tipo === "sessao") return 24 * 60 * 60 * 1000;
  if (conexao.ultimo_erro_tipo === "demora" ||
      conexao.ultimo_erro_tipo === "pagina-incompleta" ||
      conexao.ultimo_erro_tipo === "mudanca-amazon") return 30 * 60 * 1000;
  return 15 * 60 * 1000;
}
async function estadoDoUsuario(usuarioId) {
  const conexoes = await supaGet(
    "/rest/v1/kindle_conexoes?select=conectado_em,ultima_sync,ultima_tentativa,ultimo_erro,ultimo_erro_tipo,locale&user_id=eq." + usuarioId);
  const conexao = conexoes && conexoes[0];
  if (!conexao) return { conectado: false };
  const biblioteca = await supaGet(
    "/rest/v1/kindle_biblioteca?select=asin,slug_unlibrary&slug_unlibrary=not.is.null&user_id=eq." + usuarioId) || [];
  return {
    conectado: true,
    conectadoEm: conexao.conectado_em,
    ultimaSync: conexao.ultima_sync,
    ultimaTentativa: conexao.ultima_tentativa,
    ultimoErro: conexao.ultimo_erro,
    ultimoErroTipo: conexao.ultimo_erro_tipo || null,
    // Janela do freio anti-bloqueio, pra tela mostrar a espera como
    // estado normal (nunca como erro): automatica so depois de 10 min
    // da ultima atividade, manual depois de 60s.
    proximaAutomaticaEm: janelaEm(conexao, janelaAutomaticaMs(conexao)),
    proximaManualEm: janelaEm(conexao, 60 * 1000),
    total: biblioteca.length,
    casados: biblioteca.filter(b => b.slug_unlibrary).length,
  };
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (!ativo()) return res.status(200).json({ ativo: false });

  // Cron diario: sincroniza todo mundo que conectou, um por vez.
  if (req.method === "GET") {
    const esperado = process.env.CRON_SECRET || "";
    const recebido = String(req.headers["x-cron-secret"] || req.headers.authorization || "").replace(/^Bearer\s+/i, "");
    if (!esperado || recebido !== esperado) return res.status(401).json({ erro: "Esta chamada é só do agendamento interno da UnLibrary." });
    const conexoes = await supaGet(
      "/rest/v1/kindle_conexoes?select=user_id,ultima_sync,ultima_tentativa,ultimo_erro,ultimo_erro_tipo"
      + "&order=ultima_sync.asc.nullsfirst&limit=50") || [];
    let ok = 0, falhas = 0, adiados = 0;
    const comeco = Date.now();
    for (const c of conexoes) {
      // Orcamento de tempo: nao estoura o limite da funcao nem
      // martela a Amazon; quem ficou pra tras entra no proximo cron
      // (a ordem e da sincronizacao mais antiga pra mais nova).
      if (Date.now() - comeco > 50000) { adiados++; continue; }
      if (janelaEm(c, janelaAutomaticaMs(c))) { adiados++; continue; }
      try { await sincronizarUsuario(c.user_id); ok++; }
      catch (err) { falhas++; registrarErro("cron", err); }
    }
    return res.status(200).json({ ok: true, sincronizados: ok, falhas, adiados });
  }

  if (req.method !== "POST") return res.status(405).json({ erro: "Este endereço não aceita esse tipo de pedido." });
  const usuario = await usuarioDoToken(req);
  if (!usuario) return res.status(401).json({ erro: "Entre na sua conta pra continuar." });
  const corpo = await lerCorpo(req);
  const acao = corpo && corpo.acao;

  try {
    if (acao === "estado") {
      return res.status(200).json({ ativo: true, ...(await estadoDoUsuario(usuario.id)) });
    }

    if (acao === "iniciar") {
      const lib = await kindle();
      const locale = localeBrasil(lib);
      if (!locale) {
        return res.status(502).json({
          erro: "Não deu pra preparar a ida pra Amazon agora. Tenta de novo daqui a pouco; o envio de livros pro seu Kindle continua funcionando normalmente.",
        });
      }
      const inicio = await comTeto(lib.login(locale), 20000, "login");
      const sessao = inicio.session;
      await supaPost("/rest/v1/kindle_sessoes_login?on_conflict=user_id", {
        user_id: usuario.id,
        sessao_cifrada: cifrar(JSON.stringify(sessao), usuario.id),
        locale,
        expira_em: new Date(Date.now() + 30 * 60 * 1000).toISOString(),
      });
      return res.status(200).json({
        ativo: true, disponivel: true,
        loginUrl: inicio.loginUrl,
        landingUrl: typeof lib.landingUrlOf === "function" ? lib.landingUrlOf(locale) : null,
      });
    }

    if (acao === "concluir") {
      const bruto = String(corpo.codigo || "").trim();
      let codigo = bruto;
      try {
        const url = new URL(bruto);
        codigo = url.searchParams.get("openid.oa2.authorization_code")
          || url.searchParams.get("authorization_code") || url.searchParams.get("code") || "";
      } catch { /* nao era URL: trata como o codigo puro */ }
      if (!codigo || codigo.length < 8)
        return res.status(400).json({ erro: "Não achei o código nesse texto. Cola o endereço inteiro da página final da Amazon, do jeitinho que ele aparece na barra do navegador." });
      const sessoes = await supaGet("/rest/v1/kindle_sessoes_login?select=*&user_id=eq." + usuario.id);
      const sessaoLogin = sessoes && sessoes[0];
      if (!sessaoLogin || Date.parse(sessaoLogin.expira_em) < Date.now())
        return res.status(400).json({ erro: "Esse começo de conexão venceu. Toca em conectar de novo que a gente recomeça rapidinho." });
      const lib = await kindle();
      const sessao = JSON.parse(decifrar(sessaoLogin.sessao_cifrada, usuario.id));
      const credenciais = await comTeto(
        lib.register(codigo, sessao, { deviceName: "UnLibrary" }), 30000, "registro");
      await supaPost("/rest/v1/kindle_conexoes?on_conflict=user_id", {
        user_id: usuario.id,
        credencial_cifrada: cifrar(JSON.stringify(credenciais), usuario.id),
        locale: sessaoLogin.locale,
        conectado_em: new Date().toISOString(),
        ultima_sync: null,
        ultima_tentativa: null,
        ultimo_erro: null,
        ultimo_erro_tipo: null,
      });
      await supaDelete("/rest/v1/kindle_sessoes_login?user_id=eq." + usuario.id).catch(() => {});
      let sync = null, erroSync = null, erroSyncTipo = null;
      try { sync = await sincronizarUsuario(usuario.id); }
      catch (err) { erroSync = erroAmigavel(err); erroSyncTipo = tipoDoErro(err); }
      return res.status(200).json({ ativo: true, conectado: true, sync, erroSync, erroSyncTipo });
    }

    if (acao === "sincronizar") {
      const estado = await estadoDoUsuario(usuario.id);
      if (!estado.conectado) return res.status(400).json({ erro: "Sua conta Kindle ainda não está conectada aqui." });
      // Automatica (abrir conta/estante/biblioteca, voltar pra aba):
      // no maximo uma a cada 10 minutos, tambem no servidor, pra
      // varias abas/aparelhos nao virarem loop contra a Amazon.
      // Manual continua com a janela curta de 60 segundos.
      const janela = corpo.automatico
        ? janelaAutomaticaMs({
            ultimo_erro: estado.ultimoErro, ultimo_erro_tipo: estado.ultimoErroTipo })
        : (estado.ultimoErroTipo === "protecao" || estado.ultimoErroTipo === "sessao")
          ? janelaAutomaticaMs({
              ultimo_erro: estado.ultimoErro, ultimo_erro_tipo: estado.ultimoErroTipo })
          : 60 * 1000;
      const ultimaAtividade = Math.max(
        Date.parse(estado.ultimaSync || "") || 0,
        Date.parse(estado.ultimaTentativa || "") || 0);
      if (ultimaAtividade && Date.now() - ultimaAtividade < janela)
        return res.status(200).json({
          ativo: true, ...estado, recente: true, freio: true,
          proximaEm: new Date(ultimaAtividade + janela).toISOString(),
          progressoAtualizado: [],
        });
      const sync = await sincronizarUsuario(usuario.id);
      return res.status(200).json({ ativo: true, ...sync });
    }

    if (acao === "biblioteca") {
      const estado = await estadoDoUsuario(usuario.id);
      if (!estado.conectado) return res.status(200).json({ ativo: true, conectado: false, titulos: [] });
      // So progresso dos livros UnLibrary: titulo/autor/capa da
      // Amazon nao saem daqui, nem de livro comprado ou importado.
      const titulos = await supaGet(
        "/rest/v1/kindle_biblioteca?select=slug_unlibrary,read_status,pct_estimado,atualizado_em"
        + "&slug_unlibrary=not.is.null&user_id=eq." + usuario.id + "&order=slug_unlibrary.asc&limit=2000") || [];
      return res.status(200).json({ ativo: true, ...estado, titulos });
    }

    if (acao === "desconectar") {
      await supaDelete("/rest/v1/kindle_conexoes?user_id=eq." + usuario.id);
      await supaDelete("/rest/v1/kindle_biblioteca?user_id=eq." + usuario.id);
      await supaDelete("/rest/v1/kindle_sessoes_login?user_id=eq." + usuario.id).catch(() => {});
      return res.status(200).json({ ativo: true, conectado: false });
    }

    if (acao === "diagnostico") {
      // So nomes de locale e presenca de funcoes: nenhum dado de conta.
      const lib = await kindle();
      return res.status(200).json({
        ativo: true,
        locales: Object.keys(lib.KINDLE_LOCALES || {}),
        localeBrasil: localeBrasil(lib),
        funcoes: ["login", "register", "library", "readingPosition", "websiteCookies", "landingUrlOf"]
          .filter(nome => typeof lib[nome] === "function"),
      });
    }

    return res.status(400).json({ erro: "Não reconheci esse pedido. Atualiza a página e tenta de novo." });
  } catch (err) {
    registrarErro(acao, err);
    return res.status(502).json({ erro: erroAmigavel(err), erroTipo: tipoDoErro(err) });
  }
}
