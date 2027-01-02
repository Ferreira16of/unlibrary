// Entrega direta ao Kindle: EPUB ANEXADO para o endereço @kindle.com do
// usuário. Sem anexo não há livro na biblioteca do Kindle, por isso só
// responde sucesso quando um provedor aceita a mensagem com o arquivo.
//
// Rotas, nesta ordem, ligadas por variável de ambiente no Vercel:
// 0. AgentMail AGENTMAIL_API_KEY + AGENTMAIL_INBOX_ID + KINDLE_FROM_EMAIL
//    + AGENTMAIL_VERIFICADO=true (só depois do OTP confirmado; sem isso
//    a conta só envia para o email humano e a rota fica desligada)
// 1. Resend    RESEND_API_KEY + KINDLE_FROM_EMAIL (domínio verificado)
// 2. Maileroo  MAILEROO_API_KEY + KINDLE_FROM_EMAIL (domínio verificado)
// 3. turboSMTP TURBOSMTP_CONSUMER_KEY/SECRET + KINDLE_FROM_EMAIL
// 4. SMTP genérico SMTP_HOST/PORT/USER/PASS + KINDLE_FROM_EMAIL (ex.: mail.de)
// 5. Mailjet   MAILJET_API_KEY + MAILJET_SECRET_KEY + KINDLE_FROM_EMAIL
// 6. Microsoft Graph MS_CLIENT_ID + MS_REFRESH_TOKEN (caixa Outlook)
// Sem nenhuma ligada, responde 503 honesto, sem link disfarçado de envio.
import { trocarCapaEpub } from "./_capa.js";

const REMETENTE_NOME = "UnLibrary • your Classic Book, on your Kindle";
const LIMITE_BYTES = 24 * 1024 * 1024;

function rotaAtiva() {
  const from = process.env.KINDLE_FROM_EMAIL;
  if (process.env.AGENTMAIL_VERIFICADO === "true" && process.env.AGENTMAIL_API_KEY && process.env.AGENTMAIL_INBOX_ID && from) return "agentmail";
  if (process.env.RESEND_API_KEY && from) return "resend";
  if (process.env.MAILEROO_API_KEY && from) return "maileroo";
  if (process.env.TURBOSMTP_CONSUMER_KEY && process.env.TURBOSMTP_CONSUMER_SECRET && from) return "turbosmtp";
  if (process.env.SMTP_HOST && process.env.SMTP_USER && process.env.SMTP_PASS && from) return "smtp";
  if (process.env.KINDLE_MAILJET_ATIVO === "true" && process.env.MAILJET_API_KEY && process.env.MAILJET_SECRET_KEY && from) return "mailjet";
  if (process.env.MS_CLIENT_ID && process.env.MS_REFRESH_TOKEN) return "graph";
  return null;
}

function remetenteEmail(rota) {
  if (rota === "graph") return "envios.unlibrary@outlook.com";
  return process.env.KINDLE_FROM_EMAIL || "unlibrary@agentmail.to";
}

async function baixarEpub(slug, base) {
  const link = `${base}/edicoes/${encodeURIComponent(slug)}-modernizado.epub`;
  const arquivo = await fetch(link);
  if (!arquivo.ok) return { erro: { status: 404, erro: "Esse livro ainda não está pronto pra envio, mas já já fica." } };
  let bytes = Buffer.from(await arquivo.arrayBuffer());
  try {
    const capaResp = await fetch(`${base}/edicoes/${encodeURIComponent(slug)}-capa.jpg`);
    if (capaResp.ok) bytes = trocarCapaEpub(bytes, Buffer.from(await capaResp.arrayBuffer()));
  } catch { /* capa atual é melhoria; o envio não depende dela */ }
  if (bytes.length > LIMITE_BYTES) {
    return { erro: { status: 413, erro: "Esse EPUB é grande demais pro envio direto ao Kindle. Baixa ele aqui na página do livro." } };
  }
  return { bytes };
}

// Nome do anexo no Kindle: "Dom Casmurro - UnLibrary.epub". Titulo real
// com acentos; so saem os caracteres que nome de arquivo nao aceita.
function nomeArquivoKindle(titulo, slug) {
  const limpo = String(titulo || "")
    .replace(/[\\/:*?"<>|\u0000-\u001f\u007f]/g, " ")
    .replace(/\s+/g, " ").trim().replace(/[. ]+$/, "");
  const base = (limpo || slug || "livro").slice(0, 120).trim().replace(/[. ]+$/, "");
  return `${base || "livro"} - UnLibrary.epub`;
}

// O titulo que vale e o do catalogo da casa, nao o que o cliente manda:
// assim ninguem renomeia o anexo nem o assunto por fora.
async function tituloDoCatalogo(slug, base) {
  try {
    const r = await fetch(`${base}/catalogo-leve.json`);
    if (!r.ok) return null;
    const lista = await r.json();
    const livro = Array.isArray(lista) ? lista.find(x => x && x.slug === slug) : null;
    return livro && livro.titulo ? String(livro.titulo) : null;
  } catch { return null; }
}

function corpoTexto(titulo, nomeArquivo) {
  return `${titulo} — edição da UnLibrary, com a ortografia atualizada. ` +
    `O arquivo vai anexado como "${nomeArquivo}". Boa leitura!`;
}

async function viaAgentMail({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const inbox = encodeURIComponent(process.env.AGENTMAIL_INBOX_ID);
  const r = await fetch(`https://api.agentmail.to/v0/inboxes/${inbox}/messages/send`, {
    method: "POST",
    headers: {
      Authorization: "Bearer " + process.env.AGENTMAIL_API_KEY,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      to: [kindleEmail],
      subject: titulo,
      text: corpoTexto(titulo, nomeArquivo),
      attachments: [{
        filename: nomeArquivo,
        content_type: "application/epub+zip",
        content: bytes.toString("base64"),
      }],
    }),
  });
  if (!r.ok) throw new Error("agentmail " + r.status + " " + (await r.text()).slice(0, 300));
  const dados = await r.json().catch(() => ({}));
  return dados.message_id || dados.id || null;
}

async function viaResend({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      Authorization: "Bearer " + process.env.RESEND_API_KEY,
      "Content-Type": "application/json",
      "User-Agent": "UnLibrary/1.0",
    },
    body: JSON.stringify({
      from: `${REMETENTE_NOME} <${process.env.KINDLE_FROM_EMAIL}>`,
      to: [kindleEmail],
      subject: titulo,
      text: corpoTexto(titulo, nomeArquivo),
      attachments: [{ filename: nomeArquivo, content: bytes.toString("base64"), content_type: "application/epub+zip" }],
    }),
  });
  if (!r.ok) throw new Error("resend " + r.status + " " + (await r.text()).slice(0, 300));
  return (await r.json()).id || null;
}

async function viaMaileroo({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const r = await fetch("https://smtp.maileroo.com/api/v2/emails", {
    method: "POST",
    headers: { "X-Api-Key": process.env.MAILEROO_API_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: { address: process.env.KINDLE_FROM_EMAIL, display_name: REMETENTE_NOME },
      to: [{ address: kindleEmail }],
      subject: titulo,
      plain: corpoTexto(titulo, nomeArquivo),
      attachments: [{ file_name: nomeArquivo, content_type: "application/epub+zip", content: bytes.toString("base64") }],
    }),
  });
  if (!r.ok) throw new Error("maileroo " + r.status + " " + (await r.text()).slice(0, 300));
  const dados = await r.json().catch(() => ({}));
  return dados?.data?.reference_id || null;
}

async function viaTurboSmtp({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const r = await fetch("https://api.turbo-smtp.com/api/v2/mail/send", {
    method: "POST",
    headers: {
      consumerKey: process.env.TURBOSMTP_CONSUMER_KEY,
      consumerSecret: process.env.TURBOSMTP_CONSUMER_SECRET,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      from: `${REMETENTE_NOME} <${process.env.KINDLE_FROM_EMAIL}>`,
      to: kindleEmail,
      subject: titulo,
      content: corpoTexto(titulo, nomeArquivo),
      attachments: [{ name: nomeArquivo, type: "application/epub+zip", content: bytes.toString("base64") }],
    }),
  });
  if (!r.ok) throw new Error("turbosmtp " + r.status + " " + (await r.text()).slice(0, 300));
  return null;
}

async function viaMailjet({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const credenciais = Buffer.from(`${process.env.MAILJET_API_KEY}:${process.env.MAILJET_SECRET_KEY}`).toString("base64");
  const r = await fetch("https://api.mailjet.com/v3.1/send", {
    method: "POST",
    headers: { Authorization: "Basic " + credenciais, "Content-Type": "application/json" },
    body: JSON.stringify({
      Messages: [{
        From: { Email: process.env.KINDLE_FROM_EMAIL, Name: REMETENTE_NOME },
        To: [{ Email: kindleEmail }],
        Subject: titulo,
        TextPart: corpoTexto(titulo, nomeArquivo),
        Attachments: [{
          ContentType: "application/epub+zip",
          Filename: nomeArquivo,
          Base64Content: bytes.toString("base64"),
        }],
      }],
    }),
  });
  const dados = await r.json().catch(() => ({}));
  const mensagem = dados?.Messages?.[0];
  if (!r.ok || mensagem?.Status !== "success") {
    throw new Error("mailjet " + r.status + " " + JSON.stringify(dados).slice(0, 300));
  }
  return mensagem?.To?.[0]?.MessageID || null;
}

async function tokenGraph() {
  const r = await fetch("https://login.microsoftonline.com/consumers/oauth2/v2.0/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_id: process.env.MS_CLIENT_ID,
      grant_type: "refresh_token",
      refresh_token: process.env.MS_REFRESH_TOKEN,
      scope: "https://graph.microsoft.com/Mail.Send offline_access",
    }),
  });
  if (!r.ok) throw new Error("token " + r.status);
  return (await r.json()).access_token;
}

async function viaGraph({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const token = await tokenGraph();
  const r = await fetch("https://graph.microsoft.com/v1.0/me/sendMail", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({
      message: {
        subject: titulo,
        body: { contentType: "Text", content: corpoTexto(titulo, nomeArquivo) },
        toRecipients: [{ emailAddress: { address: kindleEmail } }],
        attachments: [{
          "@odata.type": "#microsoft.graph.fileAttachment",
          name: nomeArquivo,
          contentType: "application/epub+zip",
          contentBytes: bytes.toString("base64"),
        }],
      },
      saveToSentItems: true,
    }),
  });
  if (!r.ok) throw new Error("graph " + r.status + " " + (await r.text()).slice(0, 300));
  return null;
}


// SMTP mínimo com STARTTLS e AUTH LOGIN, sem dependência externa, para
// caixas gratuitas com SMTP liberado (ex.: mail.de, smtp.mail.de:587).
import net from "node:net";
import tls from "node:tls";

function sessaoSmtp(socket) {
  let buffer = "";
  const esperas = [];
  socket.on("data", (d) => {
    buffer += d.toString("utf8");
    let i;
    while ((i = buffer.indexOf("\r\n")) >= 0) {
      const linha = buffer.slice(0, i);
      buffer = buffer.slice(i + 2);
      if (/^\d{3} /.test(linha) && esperas.length) esperas.shift()(linha);
    }
  });
  return {
    ler: () => new Promise((ok, falha) => {
      const t = setTimeout(() => falha(new Error("smtp timeout")), 30000);
      esperas.push((linha) => { clearTimeout(t); ok(linha); });
    }),
    enviar: (linha) => socket.write(linha + "\r\n"),
  };
}

async function comando(sessao, linha, esperado) {
  sessao.enviar(linha);
  const resposta = await sessao.ler();
  if (!resposta.startsWith(esperado)) throw new Error("smtp " + resposta.slice(0, 160));
  return resposta;
}

async function viaSmtp({ kindleEmail, titulo, bytes, nomeArquivo }) {
  const host = process.env.SMTP_HOST;
  const porta = Number(process.env.SMTP_PORT || 587);
  const de = process.env.KINDLE_FROM_EMAIL;
  let socket = net.connect(porta, host);
  await new Promise((ok, falha) => { socket.once("connect", ok); socket.once("error", falha); });
  let sessao = sessaoSmtp(socket);
  const saudacao = await sessao.ler();
  if (!saudacao.startsWith("220")) throw new Error("smtp " + saudacao.slice(0, 160));
  await comando(sessao, "EHLO unlib.vercel.app", "250");
  await comando(sessao, "STARTTLS", "220");
  socket = tls.connect({ socket, servername: host });
  await new Promise((ok, falha) => { socket.once("secureConnect", ok); socket.once("error", falha); });
  sessao = sessaoSmtp(socket);
  await comando(sessao, "EHLO unlib.vercel.app", "250");
  await comando(sessao, "AUTH LOGIN", "334");
  await comando(sessao, Buffer.from(process.env.SMTP_USER).toString("base64"), "334");
  await comando(sessao, Buffer.from(process.env.SMTP_PASS).toString("base64"), "235");
  await comando(sessao, `MAIL FROM:<${de}>`, "250");
  await comando(sessao, `RCPT TO:<${kindleEmail}>`, "250");
  await comando(sessao, "DATA", "354");
  const fronteira = "unlibrary-" + Date.now().toString(36);
  const assunto = "=?UTF-8?B?" + Buffer.from(titulo).toString("base64") + "?=";
  const nomeRemetente = "=?UTF-8?B?" + Buffer.from(REMETENTE_NOME).toString("base64") + "?=";
  const anexo = bytes.toString("base64").replace(/(.{76})/g, "$1\r\n");
  const mensagem = [
    `From: ${nomeRemetente} <${de}>`,
    `To: <${kindleEmail}>`,
    `Subject: ${assunto}`,
    "MIME-Version: 1.0",
    `Content-Type: multipart/mixed; boundary="${fronteira}"`,
    "",
    `--${fronteira}`,
    'Content-Type: text/plain; charset="UTF-8"',
    "Content-Transfer-Encoding: 8bit",
    "",
    corpoTexto(titulo, nomeArquivo),
    "",
    `--${fronteira}`,
    `Content-Type: application/epub+zip; name*=UTF-8''${encodeURIComponent(nomeArquivo)}`,
    "Content-Transfer-Encoding: base64",
    `Content-Disposition: attachment; filename*=UTF-8''${encodeURIComponent(nomeArquivo)}`,
    "",
    anexo,
    `--${fronteira}--`,
    ".",
  ].join("\r\n");
  const fim = await comando(sessao, mensagem, "250");
  sessao.enviar("QUIT");
  socket.end();
  return fim.slice(0, 120);
}

const ROTAS = { agentmail: viaAgentMail, resend: viaResend, maileroo: viaMaileroo, turbosmtp: viaTurboSmtp, smtp: viaSmtp, mailjet: viaMailjet, graph: viaGraph };


// Seguranca: envio so com conta logada e so pro email do Kindle cadastrado
// no perfil dessa conta. Sem isso, qualquer um usava esta rota como
// remetente aberto de EPUB pra qualquer endereco, queimando a cota do dia.
const SUPA_URL = process.env.SUPABASE_URL || "https://ysfpkfqoxuzykftohzpg.supabase.co";
const SUPA_ANON = "sb_publishable_dX50EJ1g8dDOIUnXpt5ZMQ_GOrvXbIQ"; // chave publishable publica, a mesma do front

async function usuarioDoToken(req) {
  const token = String(req.headers.authorization || "").replace(/^Bearer\s+/i, "");
  if (!token) return null;
  const r = await fetch(`${SUPA_URL}/auth/v1/user`, {
    headers: { apikey: SUPA_ANON, Authorization: `Bearer ${token}` },
  });
  if (!r.ok) return null;
  const usuario = await r.json().catch(() => null);
  return usuario && usuario.id ? { ...usuario, token } : null;
}

async function kindleCadastrado(usuario) {
  const r = await fetch(
    `${SUPA_URL}/rest/v1/perfis?id=eq.${encodeURIComponent(usuario.id)}&select=kindle_email`,
    { headers: { apikey: SUPA_ANON, Authorization: `Bearer ${usuario.token}` } });
  if (!r.ok) return null;
  const linhas = await r.json().catch(() => []);
  return linhas && linhas[0] ? linhas[0].kindle_email : null;
}

const DOMINIO_KINDLE = /^[^@\s]+@(free\.)?kindle\.(com|com\.br|co\.uk|de|fr|it|es|co\.jp|com\.au|ca|in)$/i;

export default async function handler(req, res) {
  const rota = rotaAtiva();
  if (req.method === "GET") {
    return res.status(200).json({ direto: Boolean(rota), rota, remetente: REMETENTE_NOME, remetenteEmail: remetenteEmail(rota) });
  }
  if (req.method !== "POST") return res.status(405).json({ erro: "Esse caminho não aceita esse tipo de pedido." });
  const usuario = await usuarioDoToken(req);
  if (!usuario) return res.status(401).json({ erro: "Entra na sua conta pra enviar o livro pro Kindle." });
  const { slug, titulo, kindleEmail } = req.body || {};
  if (!slug || !/^[a-z0-9-]+$/i.test(slug)) return res.status(400).json({ erro: "Não recebi qual livro enviar. Abre o livro e tenta de novo." });
  if (!rota) {
    return res.status(503).json({ erro: "A entrega direta ao Kindle ainda está sendo ligada. Por enquanto, baixa o EPUB aqui na página do livro." });
  }
  const kindleValido = kindleEmail && DOMINIO_KINDLE.test(String(kindleEmail).trim());
  if (!kindleValido) return res.status(400).json({ erro: "Falta o email do seu Kindle na conta. Cadastra ele lá que a gente manda direto." });
  const cadastrado = await kindleCadastrado(usuario);
  if (!cadastrado) return res.status(400).json({ erro: "Falta o email do seu Kindle na conta. Cadastra ele lá que a gente manda direto." });
  if (String(cadastrado).trim().toLowerCase() !== String(kindleEmail).trim().toLowerCase()) {
    return res.status(403).json({ erro: "Esse email é diferente do Kindle cadastrado na sua conta. Confere lá em Minha conta." });
  }
  const base = `https://${req.headers.host}`;
  const nome = (await tituloDoCatalogo(slug, base)) ||
    String(titulo || slug).replace(/\s+/g, " ").trim().slice(0, 160) || slug;
  const nomeArquivo = nomeArquivoKindle(nome, slug);
  try {
    const epub = await baixarEpub(slug, base);
    if (epub.erro) return res.status(epub.erro.status).json({ erro: epub.erro.erro });
    const id = await ROTAS[rota]({ kindleEmail, titulo: nome, bytes: epub.bytes, nomeArquivo });
    return res.status(200).json({ ok: true, direto: true, rota, id });
  } catch (e) {
    console.error("Falha no envio direto ao Kindle", rota, e.message);
    const codigo = String(e.message || "").match(/^(agentmail|resend|maileroo|turbosmtp|smtp|mailjet|graph|token) (\d{3})/);
    const provedorStatus = codigo ? Number(codigo[2]) : null;
    const limite = provedorStatus === 429 ||
      /rate.?limit|quota|too many|limite/i.test(String(e.message || ""));
    if (limite) {
      return res.status(429).json({
        erro: "Bateu no limite de envios de hoje (100 por dia pra todo mundo junto). Tenta de novo amanhã, ou baixa o EPUB aqui na página.",
        rota, limite: true, provedorStatus,
      });
    }
    return res.status(502).json({
      erro: "O envio ao Kindle não saiu desta vez. Tenta de novo em instantes.",
      rota,
      provedorStatus,
    });
  }
}
