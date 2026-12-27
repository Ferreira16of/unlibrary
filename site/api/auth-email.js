// Hook de email do Supabase Auth: recebe confirmação, convite, recuperação,
// magic link e troca de email, verifica a assinatura e envia pelo
// AgentMail (unlibrary@agentmail.to), com EmailJS/Outlook de reserva
// (envios.unlibrary@outlook.com). Remetentes existentes, sem dominio novo:
// SPF/DKIM/DMARC sao dos provedores (agentmail.to tem DMARC p=reject;
// outlook.com tem SPF e DMARC da Microsoft) e nao da pra publicar DNS
// em dominio que nao e nosso — o que esta no nosso controle e o conteudo:
// assunto claro, texto puro junto do HTML, preheader, link no dominio
// do site e cabecalho de email automatico, sem cara de disparo em massa.
// Manda o corpo bonito em message_html e o texto puro em message; o
// template do EmailJS mostra o HTML quando ele existe
// ({{#message_html}}{{{message_html}}}{{/message_html}}{{^message_html}}{{message}}{{/message_html}}).
import crypto from "node:crypto";
import { modeloEmail, escaparHtml } from "./_modelo-email.js";

const SUPABASE_URL = "https://ysfpkfqoxuzykftohzpg.supabase.co";

const TEXTOS = {
  signup: { assunto: "Falta um toque: confirme sua conta na UnLibrary",
    sobrelinha: "Falta um toque", titulo: "Conta criada.", destaque: "Confirma o email e a estante é sua.",
    corpo: "Sua conta na UnLibrary já existe. Confirme o email para guardar livros na estante e enviar leituras ao seu Kindle.",
    botao: "Confirmar minha conta" },
  invite: { assunto: "Você foi convidado pra UnLibrary",
    sobrelinha: "Um convite", titulo: "Os clássicos,", destaque: "na sua estante.",
    corpo: "Alguém convidou você para a UnLibrary, a biblioteca de clássicos com a ortografia atualizada. Aceite o convite e crie sua senha.",
    botao: "Aceitar o convite" },
  recovery: { assunto: "Senha nova pra voltar à sua estante · UnLibrary",
    sobrelinha: "Senha nova", titulo: "Esqueceu a senha?", destaque: "A gente resolve.",
    corpo: "Você pediu para redefinir a senha da sua conta na UnLibrary. Toque no botão e escolha a senha nova.",
    botao: "Criar senha nova" },
  magiclink: { assunto: "Seu link de entrada na UnLibrary",
    sobrelinha: "Entrada direta", titulo: "Entre", destaque: "sem senha.",
    corpo: "Toque no botão para entrar na sua conta da UnLibrary. O link vale por pouco tempo e funciona uma vez.",
    botao: "Entrar na UnLibrary" },
  email_change: { assunto: "Confirme a troca de email na UnLibrary",
    sobrelinha: "Troca de email", titulo: "Confirme", destaque: "seu email novo.",
    corpo: "Você pediu para trocar o email da sua conta na UnLibrary. Confirme para concluir a troca.",
    botao: "Confirmar troca de email" },
  reauthentication: { assunto: "Seu código da UnLibrary",
    sobrelinha: "Confirmação", titulo: "Confirme", destaque: "que é você.",
    corpo: "Use o código abaixo para confirmar esta ação na sua conta da UnLibrary.",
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
  let pacote;
  try { pacote = JSON.parse(corpoBruto); }
  catch { return res.status(400).json({ error: { message: "pedido ilegível" } }); }
  const { user, email_data: dados } = pacote;
  if (!user || !dados || !(dados.email_new || user.email))
    return res.status(400).json({ error: { message: "pedido incompleto" } });
  const tipo = dados.email_action_type;
  const texto = TEXTOS[tipo] || TEXTOS.signup;
  const destino = dados.email_new || user.email;
  const link = dados.token_hash
    ? `https://unlib.vercel.app/confirmar?token_hash=${encodeURIComponent(dados.token_hash)}&type=${encodeURIComponent(tipo)}`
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
    preheader: saudacao + texto.corpo,
  });
  const mensagem = texto.botao && link
    ? `${texto.titulo} ${texto.destaque}\n\n${saudacao}${texto.corpo}\n\n${texto.botao}:\n${link}\n\nSe não foi você que pediu, ignora este email. Nada muda na sua conta.`
    : `${texto.titulo} ${texto.destaque}\n\n${saudacao}${texto.corpo}\n\nCódigo: ${dados.token || ""}\n\nSe não foi você que pediu, ignora este email. Nada muda na sua conta.`;
  // AgentMail primeiro (rota provada do envio ao Kindle); EmailJS de reserva.
  // Cada rota com teto de tempo e uma segunda tentativa curta em falha
  // passageira (rede/5xx): email de conta perdido tranca a pessoa fora.
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  async function tentar(rota, enviar) {
    for (let vez = 1; vez <= 2; vez++) {
      try {
        const r = await enviar();
        if (r.ok) return true;
        console.error(rota, "recusou email de conta", r.status);
        if (r.status < 500 && r.status !== 429) return false;
      } catch (e) {
        console.error(rota, "falhou no email de conta", e.name || "erro");
      }
      if (vez === 1) await esperar(1200);
    }
    return false;
  }
  let enviado = false;
  if (process.env.AGENTMAIL_API_KEY && process.env.AGENTMAIL_INBOX_ID &&
      process.env.AGENTMAIL_VERIFICADO === "true") {
    const inbox = encodeURIComponent(process.env.AGENTMAIL_INBOX_ID);
    enviado = await tentar("AgentMail", () =>
      fetch(`https://api.agentmail.to/v0/inboxes/${inbox}/messages/send`, {
        method: "POST",
        headers: { Authorization: "Bearer " + process.env.AGENTMAIL_API_KEY,
          "Content-Type": "application/json" },
        body: JSON.stringify({ to: [destino], subject: texto.assunto,
          text: mensagem, html: mensagemHtml,
          headers: { "Auto-Submitted": "auto-generated",
                     "X-Auto-Response-Suppress": "All" } }),
        signal: AbortSignal.timeout(15000),
      }));
  }
  if (!enviado) {
    const resposta = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: AbortSignal.timeout(15000),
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
      return res.status(502).json({ error: { message: "não foi possível enviar o email agora" } });
    }
  }
  return res.status(200).json({});
}
