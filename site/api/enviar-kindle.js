// Envia o link do livro modernizado por email via EmailJS (serviço Outlook
// envios.unlibrary@outlook.com, nome "UnLibrary • your Classic Book, on your Kindle").
// O plano gratuito do EmailJS não aceita anexo e limita a requisição a 50 KB,
// então o EPUB vai como link de download no corpo, não anexado. Por isso o
// destino é sempre o email pessoal da conta: email sem anexo pro endereço
// @kindle.com não vira livro na biblioteca. O email do Kindle continua salvo
// no perfil para a entrega direta futura, quando houver provedor com anexo.
// Credenciais só por variáveis de ambiente do Vercel:
// EMAILJS_PUBLIC_KEY, EMAILJS_PRIVATE_KEY, EMAILJS_SERVICE_ID, EMAILJS_TEMPLATE_ID.
async function enviarEmail({ para, assunto, mensagem }) {
  const resposta = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      service_id: process.env.EMAILJS_SERVICE_ID || "service_nrg8xyc",
      template_id: process.env.EMAILJS_TEMPLATE_ID || "template_iq9fbpr",
      user_id: process.env.EMAILJS_PUBLIC_KEY,
      accessToken: process.env.EMAILJS_PRIVATE_KEY,
      template_params: { to_email: para, subject: assunto, message: mensagem },
    }),
  });
  if (!resposta.ok) {
    console.error("EmailJS recusou envio", resposta.status, (await resposta.text()).slice(0, 500));
    return false;
  }
  return true;
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "método não aceito" });
  if (!process.env.EMAILJS_PUBLIC_KEY || !process.env.EMAILJS_PRIVATE_KEY) {
    return res.status(503).json({
      erro: "O envio por email está quase pronto: falta ligar o endereço de envio da biblioteca. Baixe o EPUB por enquanto.",
    });
  }
  // kindleEmail é aceito por compatibilidade, mas não recebe o link:
  // ele fica salvo no perfil para a entrega direta futura.
  const { slug, titulo, emailPessoal } = req.body || {};
  const destinoValido = emailPessoal && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(emailPessoal);
  if (!slug || !destinoValido) {
    return res.status(400).json({ erro: "Confere o email da sua conta." });
  }
  const base = `https://${req.headers.host}`;
  const link = `${base}/edicoes/${encodeURIComponent(slug)}-modernizado.epub`;
  const arquivo = await fetch(link, { method: "HEAD" });
  if (!arquivo.ok) return res.status(404).json({ erro: "Esse livro ainda não está pronto pra envio." });
  const nome = titulo || slug;
  const mensagem =
    `Seu livro da UnLibrary chegou: ${nome}.\n\n` +
    `Baixe o EPUB modernizado aqui:\n${link}\n\n` +
    `Depois é só abrir o arquivo no app Kindle ou usar o "Enviar para o Kindle" ` +
    `a partir do arquivo baixado. Boa leitura!`;
  const ok = await enviarEmail({ para: emailPessoal, assunto: nome, mensagem });
  if (!ok) return res.status(502).json({ erro: "O envio tropeçou agora. Tenta de novo em instantes." });
  return res.status(200).json({ ok: true });
}
