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
const LINK_CONTA = `${SITE}/#/conta`;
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
  const resp = await fetch(CATALOGO_URL);
  if (!resp.ok) throw new Error(`catalogo ${resp.status}`);
  const lista = await resp.json();
  if (!Array.isArray(lista) || !lista.length) throw new Error("catalogo vazio");
  return lista;
}

const linkLivro = (livro) => `${SITE}/#/livro/${encodeURIComponent(livro.slug || "")}`;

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
    body: JSON.stringify({ to: [para], subject: assunto, text: texto, html }),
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

// ---------- broadcast do cron ----------
async function broadcast() {
  const cabecalhos = cabecalhosServiceRole();
  if (!cabecalhos) {
    return { status: 503, corpo: { ok: false, erro: "SUPABASE_SERVICE_ROLE_KEY ausente no servidor: broadcast indisponivel" } };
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
                   emailsEnviados: 0, pushEnviados: 0, inicializados: 0, semNovidade: 0, falhas: 0 };
  for (const pref of preferencias) {
    try {
      if (pref.ultima_ordem_avisada === null || pref.ultima_ordem_avisada === undefined) {
        // Sem base (ligou antes desta coluna existir): fixa a base agora,
        // sem email — novidade de verdade é só o que entrar daqui pra frente.
        await atualizarUltimaOrdem(cabecalhos, pref.user_id, maior);
        resumo.inicializados++;
        continue;
      }
      const novos = livrosNovos(catalogo, pref.ultima_ordem_avisada);
      if (!novos.length) { resumo.semNovidade++; continue; }

      // Um email só por usuario nesta execucao, listando todos os novos.
      const email = montarEmailNovidades(novos);
      await enviarEmail({ para: pref.email, ...email });
      resumo.emailsEnviados++;
      // So avanca a base depois do email aceito; se o PATCH falhar, a
      // proxima execucao repete o aviso (falha contada, sem email no log).
      await atualizarUltimaOrdem(cabecalhos, pref.user_id, maior);

      if (pref.quer_push) {
        try {
          const push = await enviarPushParaUsuario(pref.user_id, {
            titulo: "UnLibrary",
            corpo: novos.length === 1
              ? `Livro novo no acervo: ${novos[0].titulo}`
              : `${novos.length} livros novos no acervo`,
            url: novos.length === 1 ? `/#/livro/${encodeURIComponent(novos[0].slug || "")}` : "/",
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
    if (req.method === "GET") return res.status(401).json({ erro: "sem autorizacao" });
    if (req.method !== "POST") return res.status(405).json({ erro: "metodo nao permitido" });

    const usuario = bearer ? await usuarioDoToken(bearer) : null;
    if (!usuario) return res.status(401).json({ erro: "token invalido" });
    const corpoReq = await lerCorpo(req);
    const acao = corpoReq?.acao;

    if (acao === "ligar") {
      if (!usuario.email) return res.status(400).json({ erro: "conta sem email" });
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
                                      erro: "avisos ligados, mas o email de confirmacao nao saiu agora" });
      }
      return res.status(200).json({ ok: true, emailEnviado: true });
    }

    if (acao === "desligar") {
      await salvarPreferenciaPropria(bearer, { user_id: usuario.id, quer_novidades: false });
      return res.status(200).json({ ok: true });
    }

    if (acao === "testar") {
      if (!usuario.email) return res.status(400).json({ erro: "conta sem email" });
      const catalogo = await baixarCatalogo();
      const exemplo = [...catalogo]
        .sort((a, b) => Number(b.ordem) - Number(a.ordem)).slice(0, 3).reverse();
      await enviarEmail({ para: usuario.email, ...montarEmailNovidades(exemplo, { exemplo: true }) });
      return res.status(200).json({ ok: true, emailEnviado: true });
    }

    return res.status(400).json({ erro: "acao desconhecida" });
  } catch (e) {
    console.error("avisar-novidades falhou:", String(e?.message || e).slice(0, 120));
    return res.status(500).json({ erro: "erro interno" });
  }
}
