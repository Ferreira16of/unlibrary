// Entrega direta ao Kindle: EPUB ANEXADO para o endereço @kindle.com do
// usuário, enviado da caixa envios.unlibrary@outlook.com via Microsoft
// Graph (Mail.Send, OAuth com refresh token da própria caixa). Sem anexo
// não há livro na biblioteca do Kindle, por isso o caminho principal é
// este. Enquanto as variáveis MS_CLIENT_ID/MS_REFRESH_TOKEN não estiverem
// ligadas no Vercel, cai para o link por email via EmailJS e a resposta
// declara direto:false, para a interface nunca prometer o que não fez.
import { modeloEmail, escaparHtml } from "./_modelo-email.js";

const REMETENTE_NOME = "UnLibrary • your Classic Book, on your Kindle";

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

async function enviarDiretoKindle({ kindleEmail, titulo, slug, base }) {
  const link = `${base}/edicoes/${encodeURIComponent(slug)}-modernizado.epub`;
  const arquivo = await fetch(link);
  if (!arquivo.ok) return { ok: false, status: 404, erro: "Esse livro ainda não está pronto pra envio, mas já já fica." };
  const bytes = Buffer.from(await arquivo.arrayBuffer());
  if (bytes.length > 45 * 1024 * 1024) return { ok: false, status: 413, erro: "Esse EPUB é grande demais pro envio direto ao Kindle. Baixa ele aqui na página do livro." };
  const token = await tokenGraph();
  const r = await fetch("https://graph.microsoft.com/v1.0/me/sendMail", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({
      message: {
        subject: titulo,
        body: { contentType: "Text", content: `${titulo} — edição em português de hoje da UnLibrary. Boa leitura!` },
        toRecipients: [{ emailAddress: { address: kindleEmail } }],
        attachments: [{
          "@odata.type": "#microsoft.graph.fileAttachment",
          name: `${slug}-modernizado.epub`,
          contentType: "application/epub+zip",
          contentBytes: bytes.toString("base64"),
        }],
      },
      saveToSentItems: true,
    }),
  });
  if (!r.ok) {
    console.error("Graph recusou envio ao Kindle", r.status, (await r.text()).slice(0, 500));
    return { ok: false, status: 502, erro: "O envio ao Kindle não saiu desta vez. Tenta de novo em instantes." };
  }
  return { ok: true, direto: true };
}

async function enviarLinkEmail({ para, assunto, mensagem, mensagemHtml }) {
  const r = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      service_id: process.env.EMAILJS_SERVICE_ID || "service_nrg8xyc",
      template_id: process.env.EMAILJS_TEMPLATE_ID || "template_iq9fbpr",
      user_id: process.env.EMAILJS_PUBLIC_KEY,
      accessToken: process.env.EMAILJS_PRIVATE_KEY,
      template_params: { to_email: para, subject: assunto, message: mensagem, message_html: mensagemHtml || "" },
    }),
  });
  return r.ok;
}

export default async function handler(req, res) {
  const diretoLigado = Boolean(process.env.MS_CLIENT_ID && process.env.MS_REFRESH_TOKEN);
  if (req.method === "GET") return res.status(200).json({ direto: diretoLigado, remetente: REMETENTE_NOME });
  if (req.method !== "POST") return res.status(405).json({ erro: "Esse caminho não aceita esse tipo de pedido." });
  const { slug, titulo, kindleEmail, emailPessoal } = req.body || {};
  if (!slug) return res.status(400).json({ erro: "Não recebi qual livro enviar. Abre o livro e tenta de novo." });
  const base = `https://${req.headers.host}`;
  const nome = titulo || slug;
  const kindleValido = kindleEmail && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(kindleEmail);
  if (diretoLigado) {
    if (!kindleValido) return res.status(400).json({ erro: "Falta o email do seu Kindle na conta. Cadastra ele lá que a gente manda direto." });
    try {
      const resultado = await enviarDiretoKindle({ kindleEmail, titulo: nome, slug, base });
      if (!resultado.ok) return res.status(resultado.status).json({ erro: resultado.erro });
      return res.status(200).json({ ok: true, direto: true });
    } catch (e) {
      console.error("Falha no envio direto ao Kindle", e.message);
      return res.status(502).json({ erro: "O envio ao Kindle não saiu desta vez. Tenta de novo em instantes." });
    }
  }
  // Reserva honesta enquanto a entrega direta não é ligada.
  const destinoValido = emailPessoal && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(emailPessoal);
  if (!destinoValido || !process.env.EMAILJS_PUBLIC_KEY) {
    return res.status(503).json({ erro: "A entrega direta ao Kindle ainda está sendo ligada. Por enquanto, baixa o EPUB aqui na página do livro." });
  }
  const link = `${base}/edicoes/${encodeURIComponent(slug)}-modernizado.epub`;
  const mensagem = `Seu livro da UnLibrary: ${nome}.\n\nBaixe o EPUB aqui:\n${link}\n\nBoa leitura!`;
  const mensagemHtml = modeloEmail({
    sobrelinha: "Seu livro chegou", titulo: nome, tituloDestaque: "",
    corpo: "Edição em português de hoje, com capa nova. Baixa o EPUB e abre no app Kindle ou manda pro seu aparelho. <strong style=\"color:#ece5d3\">Boa leitura!</strong>",
    botao: "Baixar o EPUB", link,
    nota: "Você pediu este livro na UnLibrary. Se não foi você, ignora este email.",
  });
  const ok = await enviarLinkEmail({ para: emailPessoal, assunto: nome, mensagem, mensagemHtml });
  if (!ok) return res.status(502).json({ erro: "O envio não saiu desta vez. Tenta de novo em instantes." });
  return res.status(200).json({ ok: true, direto: false });
}
