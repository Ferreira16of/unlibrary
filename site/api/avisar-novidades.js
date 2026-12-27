// avisar-novidades.js — avisos de livro novo da UnLibrary (email + push).
// Colocar em site/api/avisar-novidades.js, ao lado de _modelo-email.js e
// _push.js (entregue junto). Serverless Vercel, ESM, sem dependencias.
//
// POST autenticado (Bearer do Supabase Auth), corpo JSON:
//   {acao:"ligar"}    -> salva a preferencia do proprio usuario
//                        (quer_novidades=true, email da conta,
//                        ultima_ordem_avisada=maior ordem atual do catalogo,
//                        quer_push opcional se vier boolean no corpo) e envia
//                        email de boas-vindas de verdade confirmando.
//                        Responde {ok:true, emailEnviado:true}.
//   {acao:"desligar"} -> quer_novidades=false (o cron so avisa quem esta
//                        com quer_novidades=true, entao para email e push).
//   {acao:"testar"}   -> email de novidades de EXEMPLO so pro proprio
//                        usuario; nao mexe em ultima_ordem_avisada.
// GET/POST do cron (header x-cron-secret ou Authorization: Bearer
// CRON_SECRET, padrao Vercel Cron): broadcast com service role. No maximo
// 1 email por usuario por execucao, e so quando ha livro novo de verdade
// (ordem maior que ultima_ordem_avisada). Push junto se quer_push=true.
// Sem SUPABASE_SERVICE_ROLE_KEY o broadcast responde 503 honesto.
//
// Envs: AGENTMAIL_API_KEY, AGENTMAIL_INBOX_ID, AGENTMAIL_VERIFICADO=true
// (mesma rota provada do envio ao Kindle), SUPABASE_SERVICE_ROLE_KEY,
// CRON_SECRET, VAPID_PUBLIC_KEY/VAPID_PRIVATE_KEY/VAPID_SUBJECT (push).
// Nunca loga email inteiro nem segredo: so contagens e status.
import crypto from "node:crypto";
import { modeloEmail, escaparHtml } from "./_modelo-email.js";
import { enviarPushParaUsuario } from "./_push.js";

const SUPA_URL = process.env.SUPABASE_URL || "https://ysfpkfqoxuzykftohzpg.supabase.co";
const SUPA_ANON = "sb_publishable_dX50EJ1g8dDOIUnXpt5ZMQ_GOrvXbIQ"; // publishable publica, a mesma do front
const SITE = process.env.SITE_URL || "https://unlib.vercel.app";
const CATALOGO_URL = process.env.AVISOS_CATALOGO_URL || `${SITE}/catalogo-leve.json`;
const LINK_CONTA = `${SITE}/conta`;
const LINK_AVISOS = LINK_CONTA;
const MAX_LIVROS_NO_EMAIL = 20;

// ---------- catalogo / comparacao de ordem (exportado p/ teste) ----------
export function maiorOrdem(catalogo) {
  let maior = 0;
  for (const livro of catalogo || []) {
    const ordem = Number(livro?.ordem);
    if (Number.isFinite(ordem) && ordem > maior) maior = ordem;
  }
  return maior;
}

// Livros com ordem maior que a ultima avisada, do mais antigo pro mais novo.
// ultima null/invalida = sem base: retorna [] (quem chama inicializa a base
// sem mandar email, pra ninguem receber o catalogo inteiro como "novidade").
export function livrosNovos(catalogo, ultimaOrdemAvisada) {
  if (ultimaOrdemAvisada === null || ultimaOrdemAvisada === undefined || ultimaOrdemAvisada === "") return [];
  const ultima = Number(ultimaOrdemAvisada);
  if (!Number.isFinite(ultima)) return [];
  return (catalogo || [])
    .filter((livro) => Number.isFinite(Number(livro?.ordem)) && Number(livro.ordem) > ultima)
    .sort((a, b) => Number(a.ordem) - Number(b.ordem));
}

async function baixarCatalogo() {
  const resp = await fetch(CATALOGO_URL, { signal: AbortSignal.timeout(10000) });
  if (!resp.ok) throw new Error(`catalogo ${resp.status}`);
  const lista = await resp.json();
  if (!Array.isArray(lista) || !lista.length) throw new Error("catalogo vazio");
  return lista;
}

const linkLivro = (livro) => `${SITE}/livro/${encodeURIComponent(livro.slug || "")}`;

// ---------- montagem dos emails (exportado p/ teste) ----------
const NOTA_DESLIGAR =
  `Você recebe este aviso porque ligou as novidades na sua conta da UnLibrary. ` +
  `Pra desligar quando quiser, entra em <a href="${LINK_CONTA}" style="color:#d9a441">sua conta</a> ` +
  `e desmarca os avisos de novidades. Nada mais muda na sua conta.`;

export function montarEmailBoasVindas() {
  const assunto = "Avisos de novidades ligados na UnLibrary";
  const texto =
    "Pronto: os avisos de novidades da UnLibrary estão ligados neste email.\n\n" +
    "Quando entrar livro novo no acervo, você recebe um email só, com título, autor e link pra ler ou mandar pro Kindle. " +
    "Sem livro novo, sem email.\n\n" +
    `Pra desligar quando quiser: ${LINK_CONTA} (desmarca os avisos de novidades na sua conta).\n\n` +
    "UnLibrary · your Classic Book, on your Kindle";
  const html = modeloEmail({
    sobrelinha: "Avisos de novidades",
    titulo: "Avisos",
    tituloDestaque: "ligados",
    corpo:
      "Pronto: quando entrar livro novo no acervo, você recebe <strong>um email só</strong>, " +
      "com título, autor e link pra ler ou mandar pro Kindle. Sem livro novo, sem email — nada de caixa cheia à toa.",
    botao: "Ver minha conta",
    link: LINK_CONTA,
    nota: NOTA_DESLIGAR,
  });
  return { assunto, texto, html };
}

export function montarEmailNovidades(livros, { exemplo = false } = {}) {
  const lista = (livros || []).slice(0, MAX_LIVROS_NO_EMAIL);
  const restantes = (livros || []).length - lista.length;
  const assunto = exemplo
    ? "Exemplo: assim chegam os avisos de novidades da UnLibrary"
    : lista.length === 1
      ? `Livro novo na UnLibrary: ${lista[0].titulo}`
      : `${livros.length} livros novos na UnLibrary`;
  const linhasTexto = lista.map((l) => `- ${l.titulo}, de ${l.autor}: ${linkLivro(l)}`);
  if (restantes > 0) linhasTexto.push(`- e mais ${restantes} no acervo: ${SITE}`);
  const texto =
    (exemplo ? "Este é um email de exemplo, só pra você ver como o aviso chega.\n\n" : "") +
    (lista.length === 1 ? "Entrou livro novo no acervo:\n\n" : "Entraram livros novos no acervo:\n\n") +
    linhasTexto.join("\n") +
    `\n\nPra desligar os avisos: ${LINK_CONTA} (desmarca os avisos de novidades na sua conta).\n\n` +
    "UnLibrary · your Classic Book, on your Kindle";
  const itensHtml = lista.map((l) =>
    `<span style="display:block;padding:10px 0;border-bottom:1px solid #33362c;text-align:left">` +
    `<a href="${escaparHtml(linkLivro(l))}" style="color:#ece5d3;text-decoration:none;font-family:Georgia,'Times New Roman',serif;font-size:18px">${escaparHtml(l.titulo)}</a>` +
    `<span style="display:block;font-family:Arial,Helvetica,sans-serif;font-size:13.5px;color:#8d8570;margin-top:2px">de ${escaparHtml(l.autor)}</span></span>`
  ).join("");
  const html = modeloEmail({
    sobrelinha: exemplo ? "Exemplo de aviso" : "Novidade no acervo",
    titulo: lista.length === 1 ? "Livro novo" : "Livros novos",
    tituloDestaque: "na estante",
    corpo:
      (exemplo ? "Este é um email de <strong>exemplo</strong>, só pra você ver como o aviso chega.<br><br>" : "") +
      (lista.length === 1 ? "Entrou livro novo no acervo:" : "Entraram livros novos no acervo:") +
      `<span style="display:block;margin-top:14px">${itensHtml}</span>` +
      (restantes > 0
        ? `<span style="display:block;margin-top:12px;font-size:14px">E mais ${restantes} esperando no acervo.</span>`
        : ""),
    botao: "Abrir o acervo",
    link: SITE,
    nota: NOTA_DESLIGAR,
  });
  return { assunto, texto, html };
}

// ---------- envio via AgentMail (rota provada do Kindle) ----------
async function enviarEmail({ para, assunto, texto, html }) {
  // Aviso que a pessoa ligou: cabecalho de descadastro apontando pra
  // conta (onde o interruptor vive) e marca de email automatico —
  // e o que separa aviso legitimo de disparo na leitura do provedor.
  if (process.env.AGENTMAIL_VERIFICADO !== "true" ||
      !process.env.AGENTMAIL_API_KEY || !process.env.AGENTMAIL_INBOX_ID) {
    const erro = new Error("agentmail nao configurado");
    erro.codigo = "sem-agentmail";
    throw erro;
  }
  const inbox = encodeURIComponent(process.env.AGENTMAIL_INBOX_ID);
  const resp = await fetch(`https://api.agentmail.to/v0/inboxes/${inbox}/messages/send`, {
    method: "POST",
    headers: {
      Authorization: "Bearer " + process.env.AGENTMAIL_API_KEY,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ to: [para], subject: assunto, text: texto, html,
      headers: {
        "List-Unsubscribe": `<${LINK_CONTA}>`,
        "Auto-Submitted": "auto-generated",
        "X-Auto-Response-Suppress": "All",
      } }),
    signal: AbortSignal.timeout(15000),
  });
  if (!resp.ok) throw new Error(`agentmail ${resp.status}`);
  const dados = await resp.json().catch(() => ({}));
  return dados.message_id || dados.id || null;
}

// ---------- Supabase REST ----------
async function usuarioDoToken(token) {
  const resp = await fetch(`${SUPA_URL}/auth/v1/user`, {
    headers: { apikey: SUPA_ANON, Authorization: `Bearer ${token}` },
  });
  if (!resp.ok) return null;
  const usuario = await resp.json().catch(() => null);
  return usuario?.id ? usuario : null;
}

// Grava a preferencia do proprio usuario com o JWT dele (RLS garante o dono).
async function salvarPreferenciaPropria(token, campos) {
  const resp = await fetch(`${SUPA_URL}/rest/v1/preferencias?on_conflict=user_id`, {
    method: "POST",
    headers: {
      apikey: SUPA_ANON,
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      Prefer: "resolution=merge-duplicates,return=minimal",
    },
    body: JSON.stringify({ ...campos, atualizado_em: new Date().toISOString() }),
  });
  if (!resp.ok) throw new Error(`preferencias ${resp.status}`);
}

function cabecalhosServiceRole() {
  const chave = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!chave) return null;
  return { apikey: chave, Authorization: `Bearer ${chave}`, "Content-Type": "application/json" };
}

async function atualizarUltimaOrdem(cabecalhos, userId, ordem) {
  const resp = await fetch(
    `${SUPA_URL}/rest/v1/preferencias?user_id=eq.${encodeURIComponent(userId)}`,
    {
      method: "PATCH",
      headers: { ...cabecalhos, Prefer: "return=minimal" },
      body: JSON.stringify({ ultima_ordem_avisada: ordem, atualizado_em: new Date().toISOString() }),
    });
  if (!resp.ok) throw new Error(`atualizar ordem ${resp.status}`);
}


// ---------- aviso de pedido atendido (quem pediu / votou) ----------
// Mesma normalizacao do front (normalizarTituloPedido): sem acento,
// pontuacao vira espaco, artigo inicial sai. Autor so confirma o match:
// pedido sem autor casa pelo titulo; com autor, exige autor compativel
// (igual ou contido), pra homonimo de outro autor nao avisar errado.
export function normalizarTitulo(titulo) {
  return String(titulo || "")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().replace(/[^a-z0-9]+/g, " ").trim()
    .replace(/^(o|a|os|as|um|uma|uns|umas)\s+/, "");
}
function autorCompativel(autorPedido, autorLivro) {
  const a = normalizarTitulo(autorPedido);
  if (!a) return true;
  const b = normalizarTitulo(autorLivro);
  if (!b) return false;
  return a === b || b.includes(a) || a.includes(b);
}
export function livroDoPedido(pedido, catalogo) {
  const candidatos = (catalogo || []).filter(
    (l) => normalizarTitulo(l.titulo) === pedido.titulo_norm);
  const compativeis = candidatos.filter((l) => autorCompativel(pedido.autor, l.autor));
  // Ambiguo (mais de um livro compativel): nao avisa errado, espera humano.
  return compativeis.length === 1 ? compativeis[0] : null;
}

export function montarEmailPedido(livro, papel) {
  const pediu = papel === "pediu";
  const assunto = pediu
    ? `O livro que você pediu chegou: ${livro.titulo}`
    : `O livro em que você votou chegou: ${livro.titulo}`;
  const abertura = pediu
    ? `Você pediu ${livro.titulo}, de ${livro.autor}, e ele entrou no acervo da UnLibrary.`
    : `Você votou em ${livro.titulo}, de ${livro.autor}, e ele entrou no acervo da UnLibrary.`;
  const texto = abertura + "\n\n" +
    `Ler ou mandar pro Kindle: ${linkLivro(livro)}\n\n` +
    `Pra não receber mais avisos de pedidos: ${LINK_AVISOS} (aba Avisos da sua conta).\n\n` +
    "UnLibrary · your Classic Book, on your Kindle";
  const html = modeloEmail({
    sobrelinha: pediu ? "Seu pedido chegou" : "Seu voto chegou",
    titulo: pediu ? "O livro que você pediu" : "O livro em que você votou",
    tituloDestaque: "chegou",
    corpo: escaparHtml(abertura) +
      `<span style="display:block;margin-top:14px;font-family:Georgia,'Times New Roman',serif;font-size:20px">` +
      `${escaparHtml(livro.titulo)}</span>` +
      `<span style="display:block;font-family:Arial,Helvetica,sans-serif;font-size:13.5px;color:#8d8570;margin-top:2px">de ${escaparHtml(livro.autor)}</span>`,
    botao: "Abrir o livro",
    link: linkLivro(livro),
    nota: `Você recebe este aviso porque ${pediu ? "pediu" : "votou"} neste livro na UnLibrary. ` +
      `Pra desligar os avisos de pedidos, entra em <a href="${LINK_AVISOS}" style="color:#d9a441">sua conta</a>, aba Avisos.`,
  });
  return { assunto, texto, html };
}

async function lerServiceRole(cabecalhos, caminho) {
  const resp = await fetch(`${SUPA_URL}/rest/v1/${caminho}`, { headers: cabecalhos });
  if (!resp.ok) throw new Error(`ler ${caminho.split("?")[0]} ${resp.status}`);
  return resp.json();
}
async function emailDaConta(cabecalhos, userId) {
  const resp = await fetch(`${SUPA_URL}/auth/v1/admin/users/${encodeURIComponent(userId)}`,
    { headers: cabecalhos });
  if (!resp.ok) return null;
  const usuario = await resp.json().catch(() => null);
  return usuario?.email || null;
}

// Casa pedidos abertos com o catalogo, marca atendido e avisa quem pediu
// e quem votou: email (pedir/votar e o opt-in), push se houver assinatura
// no aparelho, e registro pro aviso no site. Uma vez so por pessoa e
// pedido (unique em avisos_pedido). Retorna mapa userId -> slugs ja
// avisados nesta execucao, pra o broadcast geral nao duplicar o livro.
export async function avisarPedidosAtendidos(cabecalhos, catalogo, resumo) {
  const avisados = new Map();
  const pedidos = await lerServiceRole(cabecalhos,
    "pedidos_livro?select=id,user_id,titulo,autor,titulo_norm,livro_slug,atendido_em&limit=1000");
  const abertos = pedidos.filter((p) => !p.atendido_em);
  if (!abertos.length) return avisados;
  const votos = await lerServiceRole(cabecalhos,
    "votos_pedidos?select=pedido_id,user_id&limit=10000");
  const prefs = await lerServiceRole(cabecalhos,
    "preferencias?select=user_id,email,quer_avisos_pedido&limit=1000");
  const prefPorUsuario = new Map(prefs.map((p) => [p.user_id, p]));

  for (const pedido of abertos) {
    const livro = livroDoPedido(pedido, catalogo);
    if (!livro) continue;
    // Marca atendido primeiro: a pagina de pedidos mostra "Chegou"
    // mesmo se algum aviso falhar e precisar de nova tentativa.
    const respMarca = await fetch(
      `${SUPA_URL}/rest/v1/pedidos_livro?id=eq.${encodeURIComponent(pedido.id)}&atendido_em=is.null`,
      { method: "PATCH", headers: { ...cabecalhos, Prefer: "return=minimal" },
        body: JSON.stringify({ livro_slug: livro.slug, atendido_em: new Date().toISOString() }) });
    if (!respMarca.ok) { resumo.falhas++; continue; }
    resumo.pedidosAtendidos++;

    const pessoas = new Map();
    pessoas.set(pedido.user_id, "pediu");
    for (const v of votos) {
      if (v.pedido_id === pedido.id && !pessoas.has(v.user_id))
        pessoas.set(v.user_id, "votou");
    }
    for (const [userId, papel] of pessoas) {
      const pref = prefPorUsuario.get(userId);
      const desligado = pref && pref.quer_avisos_pedido === false;
      // Claim antes de enviar: unique garante uma vez so, mesmo com
      // cron repetido ou execucoes sobrepostas.
      const respClaim = await fetch(`${SUPA_URL}/rest/v1/avisos_pedido?on_conflict=pedido_id,user_id`, {
        method: "POST",
        headers: { ...cabecalhos, Prefer: "resolution=ignore-duplicates,return=representation" },
        body: JSON.stringify({
          pedido_id: pedido.id, user_id: userId, livro_slug: livro.slug, papel,
          visto_site_em: desligado ? new Date().toISOString() : null,
        }),
      });
      if (!respClaim.ok) { resumo.falhas++; continue; }
      const claim = await respClaim.json().catch(() => []);
      if (!claim.length) continue; // ja avisado antes
      if (desligado) continue;
      if (!avisados.has(userId)) avisados.set(userId, new Set());
      avisados.get(userId).add(livro.slug);

      const email = pref?.email || await emailDaConta(cabecalhos, userId);
      let emailOk = false;
      if (email) {
        try {
          await enviarEmail({ para: email, ...montarEmailPedido(livro, papel) });
          emailOk = true;
          resumo.emailsPedido++;
        } catch { resumo.falhas++; }
      }
      if (!emailOk) {
        // Sem email nao conta como avisado: apaga o claim pra tentar
        // de novo na proxima execucao, em vez de perder o aviso.
        await fetch(`${SUPA_URL}/rest/v1/avisos_pedido?id=eq.${encodeURIComponent(claim[0].id)}`,
          { method: "DELETE", headers: cabecalhos }).catch(() => {});
        avisados.get(userId).delete(livro.slug);
        continue;
      }
      const agora = new Date().toISOString();
      let pushOk = false;
      try {
        const push = await enviarPushParaUsuario(userId, {
          titulo: "UnLibrary",
          corpo: papel === "pediu"
            ? `O livro que você pediu chegou: ${livro.titulo}`
            : `O livro em que você votou chegou: ${livro.titulo}`,
          url: `/l/${encodeURIComponent(livro.slug)}`,
        });
        pushOk = push.enviados > 0;
        resumo.pushPedido += push.enviados;
      } catch { /* push e bonus: email e site ja avisaram */ }
      await fetch(`${SUPA_URL}/rest/v1/avisos_pedido?id=eq.${encodeURIComponent(claim[0].id)}`,
        { method: "PATCH", headers: { ...cabecalhos, Prefer: "return=minimal" },
          body: JSON.stringify({ email_enviado_em: agora,
            push_enviado_em: pushOk ? agora : null }) }).catch(() => {});
    }
  }
  return avisados;
}

// ---------- broadcast do cron ----------
async function broadcast() {
  const cabecalhos = cabecalhosServiceRole();
  if (!cabecalhos) {
    return { status: 503, corpo: { ok: false, erro: "Os avisos estão desligados no servidor neste momento." } };
  }
  const catalogo = await baixarCatalogo();
  const maior = maiorOrdem(catalogo);
  const resp = await fetch(
    `${SUPA_URL}/rest/v1/preferencias?quer_novidades=eq.true&email=not.is.null` +
    `&select=user_id,email,ultima_ordem_avisada,quer_push&limit=1000`,
    { headers: cabecalhos });
  if (!resp.ok) throw new Error(`ler preferencias ${resp.status}`);
  const preferencias = await resp.json();

  const resumo = { ok: true, maiorOrdem: maior, inscritos: preferencias.length,
                   emailsEnviados: 0, pushEnviados: 0, inicializados: 0, semNovidade: 0, falhas: 0,
                   pedidosAtendidos: 0, emailsPedido: 0, pushPedido: 0 };
  let avisadosPedido = new Map();
  try {
    avisadosPedido = await avisarPedidosAtendidos(cabecalhos, catalogo, resumo);
  } catch { resumo.falhas++; }
  for (const pref of preferencias) {
    try {
      if (pref.ultima_ordem_avisada === null || pref.ultima_ordem_avisada === undefined) {
        // Sem base (ligou antes desta coluna existir): fixa a base agora,
        // sem email — novidade de verdade é só o que entrar daqui pra frente.
        await atualizarUltimaOrdem(cabecalhos, pref.user_id, maior);
        resumo.inicializados++;
        continue;
      }
      const jaAvisados = avisadosPedido.get(pref.user_id) || new Set();
      const novos = livrosNovos(catalogo, pref.ultima_ordem_avisada)
        .filter((l) => !jaAvisados.has(l.slug));
      if (!novos.length) {
        // So tinha livro ja avisado pelo pedido: avanca a base sem
        // mandar segundo email do mesmo livro.
        if (jaAvisados.size) await atualizarUltimaOrdem(cabecalhos, pref.user_id, maior);
        else resumo.semNovidade++;
        continue;
      }

      // Um email só por usuario nesta execucao, listando todos os novos.
      const email = montarEmailNovidades(novos);
      await enviarEmail({ para: pref.email, ...email });
      resumo.emailsEnviados++;
      // So avanca a base depois do email aceito; se o PATCH falhar, a
      // proxima execucao repete o aviso (falha contada, sem email no log).
      await atualizarUltimaOrdem(cabecalhos, pref.user_id, maior);

      { // push: ter assinatura no aparelho ja e o consentimento
        try {
          const push = await enviarPushParaUsuario(pref.user_id, {
            titulo: "UnLibrary",
            corpo: novos.length === 1
              ? `Livro novo no acervo: ${novos[0].titulo}`
              : `${novos.length} livros novos no acervo`,
            url: novos.length === 1 ? `/livro/${encodeURIComponent(novos[0].slug || "")}` : "/",
          });
          resumo.pushEnviados += push.enviados;
        } catch { resumo.falhas++; }
      }
    } catch {
      resumo.falhas++;
    }
  }
  return { status: 200, corpo: resumo };
}

// ---------- handler ----------
async function lerCorpo(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") { try { return JSON.parse(req.body); } catch { return {}; } }
  const partes = [];
  for await (const parte of req) partes.push(parte);
  try { return JSON.parse(Buffer.concat(partes).toString("utf8") || "{}"); } catch { return {}; }
}

function segredoConfere(recebido) {
  const esperado = process.env.CRON_SECRET || "";
  if (!esperado || !recebido) return false;
  const a = Buffer.from(String(recebido));
  const b = Buffer.from(esperado);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

export default async function handler(req, res) {
  try {
    // Cron: x-cron-secret ou Authorization: Bearer CRON_SECRET (Vercel Cron).
    const bearer = String(req.headers.authorization || "").replace(/^Bearer\s+/i, "");
    if (segredoConfere(req.headers["x-cron-secret"]) || segredoConfere(bearer)) {
      const { status, corpo } = await broadcast();
      return res.status(status).json(corpo);
    }
    if (req.method === "GET") return res.status(401).json({ erro: "Esta chamada é só do agendamento interno da UnLibrary." });
    if (req.method !== "POST") return res.status(405).json({ erro: "Este endereço não aceita esse tipo de pedido." });

    const usuario = bearer ? await usuarioDoToken(bearer) : null;
    if (!usuario) return res.status(401).json({ erro: "Sua sessão venceu. Entra de novo pra mexer nos avisos." });
    const corpoReq = await lerCorpo(req);
    const acao = corpoReq?.acao;

    if (acao === "ligar") {
      if (!usuario.email) return res.status(400).json({ erro: "Sua conta ainda não tem email confirmado pra receber avisos." });
      const catalogo = await baixarCatalogo();
      const campos = {
        user_id: usuario.id,
        quer_novidades: true,
        email: usuario.email,
        ultima_ordem_avisada: maiorOrdem(catalogo),
      };
      if (typeof corpoReq.quer_push === "boolean") campos.quer_push = corpoReq.quer_push;
      await salvarPreferenciaPropria(bearer, campos);
      try {
        await enviarEmail({ para: usuario.email, ...montarEmailBoasVindas() });
      } catch (e) {
        // Preferencia salva, mas o email de confirmacao nao saiu: diz a verdade.
        return res.status(502).json({ ok: false, preferenciaSalva: true, emailEnviado: false,
                                      erro: "Avisos ligados, mas o email de confirmação não saiu agora. Ele não é necessário pra funcionar." });
      }
      return res.status(200).json({ ok: true, emailEnviado: true });
    }

    if (acao === "desligar") {
      await salvarPreferenciaPropria(bearer, { user_id: usuario.id, quer_novidades: false });
      return res.status(200).json({ ok: true });
    }

    if (acao === "pedido-ligar" || acao === "pedido-desligar") {
      await salvarPreferenciaPropria(bearer, {
        user_id: usuario.id,
        quer_avisos_pedido: acao === "pedido-ligar",
        ...(usuario.email ? { email: usuario.email } : {}),
      });
      return res.status(200).json({ ok: true });
    }

    if (acao === "testar") {
      if (!usuario.email) return res.status(400).json({ erro: "Sua conta ainda não tem email confirmado pra receber avisos." });
      const catalogo = await baixarCatalogo();
      const exemplo = [...catalogo]
        .sort((a, b) => Number(b.ordem) - Number(a.ordem)).slice(0, 3).reverse();
      await enviarEmail({ para: usuario.email, ...montarEmailNovidades(exemplo, { exemplo: true }) });
      return res.status(200).json({ ok: true, emailEnviado: true });
    }

    return res.status(400).json({ erro: "Não reconheci esse pedido. Atualiza a página e tenta de novo." });
  } catch (e) {
    console.error("avisar-novidades falhou:", String(e?.message || e).slice(0, 120));
    return res.status(500).json({ erro: "Não deu pra concluir agora. Tenta de novo daqui a pouco." });
  }
}
