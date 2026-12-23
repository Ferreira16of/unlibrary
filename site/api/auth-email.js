// Hook de email do Supabase Auth: recebe confirmação, convite, recuperação,
// magic link e troca de email, verifica a assinatura e envia pelo EmailJS
// (serviço Outlook envios.unlibrary@outlook.com, nome de exibição
// "UnLibrary • your Classic Book, on your Kindle").
// Manda o corpo bonito em message_html e o texto puro em message; o
// template do EmailJS mostra o HTML quando ele existe
// ({{#message_html}}{{{message_html}}}{{/message_html}}{{^message_html}}{{message}}{{/message_html}}).
import crypto from "node:crypto";
import { modeloEmail, escaparHtml } from "./_modelo-email.js";

const SUPABASE_URL = "https://ysfpkfqoxuzykftohzpg.supabase.co";

const TEXTOS = {
  signup: { assunto: "Falta um toque: confirme sua conta na UnLibrary",
    sobrelinha: "Falta um toque", titulo: "Conta criada.", destaque: "Confirma o email e a estante é sua.",
    corpo: "Sua conta na UnLibrary já existe. Confirma o email pra guardar livros na sua estante e mandar suas leituras pro Kindle.",
    botao: "Confirmar minha conta" },
  invite: { assunto: "Você foi convidado pra UnLibrary",
    sobrelinha: "Um convite", titulo: "Os clássicos,", destaque: "na sua estante.",
    corpo: "Alguém te convidou pra UnLibrary: clássicos com capa nova e escrita atualizada, pra baixar em EPUB e PDF ou ler no Kindle. Aceita o convite e cria sua senha.",
    botao: "Aceitar o convite" },
  recovery: { assunto: "Senha nova pra voltar à sua estante · UnLibrary",
    sobrelinha: "Senha nova", titulo: "Esqueceu a senha?", destaque: "A gente resolve.",
    corpo: "Você pediu pra redefinir a senha da sua conta na UnLibrary. Toca no botão, escolhe a senha nova e volta pra sua estante.",
    botao: "Criar senha nova" },
  magiclink: { assunto: "Seu link de entrada na UnLibrary",
    sobrelinha: "Entrada direta", titulo: "Entre", destaque: "sem senha.",
    corpo: "Toca no botão pra entrar na sua conta da UnLibrary. O link vale por pouco tempo e só funciona uma vez.",
    botao: "Entrar na UnLibrary" },
  email_change: { assunto: "Confirme a troca de email na UnLibrary",
    sobrelinha: "Troca de email", titulo: "Confirme", destaque: "seu email novo.",
    corpo: "Você pediu pra trocar o email da sua conta na UnLibrary. Confirma pra concluir a troca.",
    botao: "Confirmar troca de email" },
  reauthentication: { assunto: "Seu código da UnLibrary",
    sobrelinha: "Confirmação", titulo: "Confirme", destaque: "que é você.",
    corpo: "Usa o código abaixo pra confirmar esta ação na sua conta da UnLibrary.",
    botao: null },
};

function assinaturaValida(req, corpoBruto) {
  const segredo = (process.env.AUTH_HOOK_SECRET || "").replace(/^v1,whsec_|^whsec_/, "");
  if (!segredo) return false;
  const id = req.headers["webhook-id"] || "";
  const ts = req.headers["webhook-timestamp"] || "";
  const assinaturas = req.headers["webhook-signature"] || "";
  // Janela de 5 minutos: webhook capturado nao pode ser reenviado depois.
  const tsNum = Number(ts);
  if (!Number.isFinite(tsNum) || Math.abs(Date.now() / 1000 - tsNum) > 300) return false;
  const esperado = crypto
    .createHmac("sha256", Buffer.from(segredo, "base64"))
    .update(`${id}.${ts}.${corpoBruto}`)
    .digest("base64");
  return assinaturas.split(" ").some((c) => {
    const valor = c.replace(/^v1,/, "");
    const a = Buffer.from(valor);
    const b = Buffer.from(esperado);
    return a.length === b.length && crypto.timingSafeEqual(a, b);
  });
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ error: { message: "método não aceito" } });
  const partes = [];
  for await (const parte of req) partes.push(parte);
  const corpoBruto = Buffer.concat(partes).toString("utf8");
  if (!assinaturaValida(req, corpoBruto)) {
    return res.status(401).json({ error: { message: "assinatura inválida" } });
  }
  const { user, email_data: dados } = JSON.parse(corpoBruto);
  const tipo = dados.email_action_type;
  const texto = TEXTOS[tipo] || TEXTOS.signup;
  const destino = dados.email_new || user.email;
  const link = dados.token_hash
    ? `https://unlib.vercel.app/#/confirmar?token_hash=${encodeURIComponent(dados.token_hash)}&type=${encodeURIComponent(tipo)}`
    : null;
  const nome = ((user.user_metadata || {}).nome || "").trim().split(" ")[0];
  const saudacao = nome ? `Oi, ${nome}. ` : "";
  const corpoHtml = escaparHtml(saudacao + texto.corpo) +
    (!texto.botao && dados.token
      ? `<br><br><span style="font-family:'Courier New',monospace;font-size:30px;letter-spacing:6px;color:#ece5d3">${escaparHtml(dados.token)}</span>`
      : "");
  const mensagemHtml = modeloEmail({
    sobrelinha: texto.sobrelinha, titulo: texto.titulo, tituloDestaque: texto.destaque,
    corpo: corpoHtml, botao: texto.botao, link,
  });
  const mensagem = texto.botao && link
    ? `${texto.titulo} ${texto.destaque}\n\n${saudacao}${texto.corpo}\n\n${texto.botao}:\n${link}\n\nSe não foi você que pediu, ignora este email. Nada muda na sua conta.`
    : `${texto.titulo} ${texto.destaque}\n\n${saudacao}${texto.corpo}\n\nCódigo: ${dados.token || ""}\n\nSe não foi você que pediu, ignora este email. Nada muda na sua conta.`;
  // AgentMail primeiro (rota provada do envio ao Kindle); EmailJS de reserva.
  let enviado = false;
  if (process.env.AGENTMAIL_API_KEY && process.env.AGENTMAIL_INBOX_ID &&
      process.env.AGENTMAIL_VERIFICADO === "true") {
    try {
      const inbox = encodeURIComponent(process.env.AGENTMAIL_INBOX_ID);
      const r = await fetch(`https://api.agentmail.to/v0/inboxes/${inbox}/messages/send`, {
        method: "POST",
        headers: { Authorization: "Bearer " + process.env.AGENTMAIL_API_KEY,
          "Content-Type": "application/json" },
        body: JSON.stringify({ to: [destino], subject: texto.assunto,
          text: mensagem, html: mensagemHtml }),
      });
      enviado = r.ok;
      if (!r.ok) console.error("AgentMail recusou email de conta", r.status);
    } catch (e) { console.error("AgentMail falhou no email de conta", e.message); }
  }
  if (!enviado) {
    const resposta = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        service_id: process.env.EMAILJS_SERVICE_ID || "service_nrg8xyc",
        template_id: process.env.EMAILJS_TEMPLATE_ID || "template_iq9fbpr",
        user_id: process.env.EMAILJS_PUBLIC_KEY,
        accessToken: process.env.EMAILJS_PRIVATE_KEY,
        template_params: { to_email: destino, subject: texto.assunto, message: mensagem, message_html: mensagemHtml },
      }),
    });
    if (!resposta.ok) {
      console.error("EmailJS recusou email de conta", resposta.status, (await resposta.text()).slice(0, 500));
      return res.status(502).json({ error: { message: "envio falhou" } });
    }
  }
  return res.status(200).json({});
}
