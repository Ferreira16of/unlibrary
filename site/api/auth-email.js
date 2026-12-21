// Hook de email do Supabase Auth: recebe confirmação, convite, recuperação,
// magic link e troca de email, verifica a assinatura e envia pelo Mailjet
// com o remetente da casa. Templates iguais aos de lote-lista/modelos_email.py.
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

function modelo(titulo, corpo, botao, link, token) {
  const acao = botao && link
    ? `<p style="margin:0 0 28px"><a href="${link}" style="background:#262019;color:#f4efe4;text-decoration:none;padding:13px 26px;border-radius:999px;font-size:15px;display:inline-block">${botao}</a></p>
<p style="font-size:13px;line-height:1.6;color:#6f6450;margin:0">Se o botão não abrir, copie este endereço no navegador:<br>${link}<br><br>Se não foi você que pediu, ignore este email — nada muda na sua conta.</p>`
    : `<p style="font-size:32px;letter-spacing:6px;margin:0 0 24px">${token || ""}</p>
<p style="font-size:13px;line-height:1.6;color:#6f6450;margin:0">Se não foi você que pediu, ignore este email — nada muda na sua conta.</p>`;
  return `<div style="background:#f4efe4;padding:32px 16px;font-family:Georgia,'Times New Roman',serif;color:#262019">
<div style="max-width:520px;margin:0 auto;background:#fffdf7;border:1px solid #ddd2b8;border-radius:14px;padding:36px 32px">
<p style="margin:0 0 4px;font-size:13px;letter-spacing:3px;color:#8a6d2f">UNLIBRARY</p>
<h1 style="margin:0 0 16px;font-size:26px;line-height:1.25">${titulo}</h1>
<p style="font-size:16px;line-height:1.65;margin:0 0 24px">${corpo}</p>
${acao}
</div>
<p style="text-align:center;font-size:12px;color:#8a7c5f;margin:18px 0 0">Clássicos em português de hoje, pra baixar e ler no Kindle.</p>
</div>`;
}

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
  const remetente = process.env.EMAIL_REMETENTE || "envios.unlibrary@outlook.com";
  const nomeRemetente = process.env.EMAIL_REMETENTE_NOME || "UnLibrary • your Classic Book, on your Kindle";
  const resposta = await fetch("https://api.mailjet.com/v3.1/send", {
    method: "POST",
    headers: {
      Authorization: "Basic " + Buffer.from(`${process.env.MAILJET_API_KEY}:${process.env.MAILJET_SECRET_KEY}`).toString("base64"),
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      Messages: [{
        From: { Email: remetente, Name: nomeRemetente },
        To: [{ Email: destino }],
        Subject: assunto,
        HTMLPart: modelo(titulo, corpo, botao, link, dados.token),
        TextPart: `${titulo}\n\n${corpo}\n\n${link || dados.token || ""}`,
      }],
    }),
  });
  const resultado = await resposta.json().catch(() => null);
  if (!resposta.ok || resultado?.Messages?.[0]?.Status !== "success") {
    console.error("Mailjet recusou email de conta", resposta.status, JSON.stringify(resultado).slice(0, 800));
    return res.status(502).json({ error: { message: "envio falhou" } });
  }
  return res.status(200).json({});
}
