// Envia o EPUB modernizado pro Kindle da pessoa (Send to Kindle por email).
// Remetente: envios.unlibrary@outlook.com, verificado no Mailjet, com nome
// de exibição "UnLibrary • your Classic Book, on your Kindle".
// Credenciais só por variáveis de ambiente do projeto no Vercel:
// MAILJET_API_KEY, MAILJET_SECRET_KEY, EMAIL_REMETENTE, EMAIL_REMETENTE_NOME.
// Sem elas, responde erro claro em vez de fingir envio.
const LIMITE_BYTES = 50 * 1024 * 1024; // limite do Send to Kindle

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "método não aceito" });
  const remetente = process.env.EMAIL_REMETENTE || "envios.unlibrary@outlook.com";
  const nomeRemetente =
    process.env.EMAIL_REMETENTE_NOME || "UnLibrary • your Classic Book, on your Kindle";
  const apiKey = process.env.MAILJET_API_KEY;
  const secretKey = process.env.MAILJET_SECRET_KEY;
  if (!apiKey || !secretKey) {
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
  const destinatarios = [{ Email: kindleEmail }];
  if (copiaEmail && emailPessoal) destinatarios.push({ Email: emailPessoal });
  const resposta = await fetch("https://api.mailjet.com/v3.1/send", {
    method: "POST",
    headers: {
      Authorization: "Basic " + Buffer.from(`${apiKey}:${secretKey}`).toString("base64"),
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      Messages: [
        {
          From: { Email: remetente, Name: nomeRemetente },
          To: destinatarios,
          Subject: titulo || slug,
          TextPart: "Seu livro da UnLibrary chegou. Boa leitura!",
          Attachments: [
            {
              ContentType: "application/epub+zip",
              Filename: `${slug}.epub`,
              Base64Content: dados.toString("base64"),
            },
          ],
        },
      ],
    }),
  });
  if (!resposta.ok) {
    return res.status(502).json({ erro: "O envio tropeçou agora. Tenta de novo em instantes." });
  }
  const corpo = await resposta.json().catch(() => null);
  const status = corpo?.Messages?.[0]?.Status;
  if (status && status !== "success") {
    return res.status(502).json({ erro: "O envio tropeçou agora. Tenta de novo em instantes." });
  }
  return res.status(200).json({ ok: true });
}
