// Hook de email do Supabase Auth: recebe confirmação, convite, recuperação,
// magic link e troca de email, verifica a assinatura e envia pelo EmailJS
// (serviço Outlook envios.unlibrary@outlook.com). O template do EmailJS usa
// {{message}} em texto, então o corpo vai em texto com o link, sem HTML.
import crypto from "node:crypto";

const SUPABASE_URL = "https://ysfpkfqoxuzykftohzpg.supabase.co";

const TEXTOS = {
  signup: ["Confirme sua conta na UnLibrary", "Falta um toque pra sua estante",
    "Você criou uma conta na UnLibrary. Confirme o email pra guardar livros na sua estante e mandar suas leituras pro Kindle.",
    "Confirmar minha conta"],
  invite: ["Você foi convidado pra UnLibrary", "Um convite pra ler os clássicos",
    "Alguém te convidou pra UnLibrary: clássicos em português de hoje, com capa nova, pra baixar em EPUB e PDF ou mandar direto pro Kindle. Aceite o convite e crie sua senha.",
    "Aceitar o convite"],
  recovery: ["Redefinir sua senha da UnLibrary", "Senha nova, leitura de volta",
    "Você pediu pra redefinir a senha da sua conta na UnLibrary. Toque no botão, escolha a senha nova e volte pra sua estante.",
    "Criar senha nova"],
  magiclink: ["Seu link de entrada na UnLibrary", "Entre sem senha",
    "Toque no botão pra entrar na sua conta da UnLibrary. O link vale por pouco tempo e só funciona uma vez.",
    "Entrar na UnLibrary"],
  email_change: ["Confirme a troca de email na UnLibrary", "Confirme seu email novo",
    "Você pediu pra trocar o email da sua conta na UnLibrary. Confirme pra concluir a troca.",
    "Confirmar troca de email"],
  reauthentication: ["Seu código da UnLibrary", "Confirme que é você",
    "Use o código abaixo pra confirmar esta ação na sua conta da UnLibrary.",
    null],
};

function assinaturaValida(req, corpoBruto) {
  const segredo = (process.env.AUTH_HOOK_SECRET || "").replace(/^v1,whsec_|^whsec_/, "");
  if (!segredo) return false;
  const id = req.headers["webhook-id"] || "";
  const ts = req.headers["webhook-timestamp"] || "";
  const assinaturas = req.headers["webhook-signature"] || "";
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
  const [assunto, titulo, corpo, botao] = TEXTOS[tipo] || TEXTOS.signup;
  const destino = dados.email_new || user.email;
  const link = dados.token_hash
    ? `${SUPABASE_URL}/auth/v1/verify?token=${encodeURIComponent(dados.token_hash)}&type=${encodeURIComponent(tipo)}&redirect_to=${encodeURIComponent(dados.redirect_to || "https://unlib.vercel.app")}`
    : null;
  const mensagem = botao && link
    ? `${titulo}\n\n${corpo}\n\n${botao}:\n${link}\n\nSe não foi você que pediu, ignore este email — nada muda na sua conta.`
    : `${titulo}\n\n${corpo}\n\nCódigo: ${dados.token || ""}\n\nSe não foi você que pediu, ignore este email — nada muda na sua conta.`;
  const resposta = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      service_id: process.env.EMAILJS_SERVICE_ID || "service_nrg8xyc",
      template_id: process.env.EMAILJS_TEMPLATE_ID || "template_iq9fbpr",
      user_id: process.env.EMAILJS_PUBLIC_KEY,
      accessToken: process.env.EMAILJS_PRIVATE_KEY,
      template_params: { to_email: destino, subject: assunto, message: mensagem },
    }),
  });
  if (!resposta.ok) {
    console.error("EmailJS recusou email de conta", resposta.status, (await resposta.text()).slice(0, 500));
    return res.status(502).json({ error: { message: "envio falhou" } });
  }
  return res.status(200).json({});
}
