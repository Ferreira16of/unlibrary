// Envia o EPUB modernizado pro Kindle da pessoa (Send to Kindle por email).
// Remetente real e estável: configurado por variáveis de ambiente do projeto
// (EMAIL_REMETENTE + BREVO_API_KEY). Sem isso, responde erro claro em vez de
// fingir envio. Domínio vercel.app não aceita registros DNS próprios, então
// o remetente é um endereço verificado no provedor; com domínio próprio no
// futuro, basta trocar as variáveis e publicar SPF/DKIM do provedor.
const LIMITE_BYTES = 50 * 1024 * 1024; // limite do Send to Kindle

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "método não aceito" });
  const remetente = process.env.EMAIL_REMETENTE;
  const chave = process.env.BREVO_API_KEY;
  if (!remetente || !chave) {
    return res.status(503).json({
      erro: "O envio pro Kindle está quase pronto: falta ligar o endereço de envio da biblioteca. Baixe o EPUB por enquanto.",
    });
  }
  const { slug, titulo, kindleEmail, copiaEmail, emailPessoal } = req.body || {};
  if (!slug || !kindleEmail || !/^[^@\s]+@kindle\.com$/i.test(kindleEmail)) {
    return res.status(400).json({ erro: "Confere o email do Kindle no seu perfil." });
  }
  const base = `https://${req.headers.host}`;
  const arquivo = await fetch(`${base}/edicoes/${encodeURIComponent(slug)}-modernizado.epub`);
  if (!arquivo.ok) return res.status(404).json({ erro: "Esse livro ainda não está pronto pra envio." });
  const dados = Buffer.from(await arquivo.arrayBuffer());
  if (dados.length > LIMITE_BYTES) {
    return res.status(413).json({ erro: "Esse arquivo passa do limite de envio do Kindle. Baixe o EPUB direto." });
  }
  const destinatarios = [{ email: kindleEmail }];
  if (copiaEmail && emailPessoal) destinatarios.push({ email: emailPessoal });
  const resposta = await fetch("https://api.brevo.com/v3/smtp/email", {
    method: "POST",
    headers: { "api-key": chave, "Content-Type": "application/json" },
    body: JSON.stringify({
      sender: { email: remetente, name: "UnLibrary" },
      to: destinatarios,
      subject: titulo || slug,
      textContent: "Seu livro da UnLibrary chegou. Boa leitura!",
      attachment: [{ name: `${slug}.epub`, content: dados.toString("base64") }],
    }),
  });
  if (!resposta.ok) {
    return res.status(502).json({ erro: "O envio tropeçou agora. Tenta de novo em instantes." });
  }
  return res.status(200).json({ ok: true });
}
