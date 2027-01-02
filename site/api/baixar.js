import { trocarCapaEpub, corrigirPdfNaEntrega } from "./_capa.js";

/* UnLibrary — download com nome de gente, metadados certos e a capa
   atual da casa dentro do arquivo (EPUB e PDF).
   O arquivo no servidor tem nome de slug (1984-modernizado.pdf);
   quem baixa recebe "1984 - George Orwell - UnLibrary.pdf".
   No PDF, o título interno (o que o leitor mostra no cabeçalho)
   também é corrigido na entrega, sem regenerar o acervo. */

function nomeBonito(titulo, autor, formato) {
  const limpo = (s) => String(s || "").replace(/[\\/:*?"<>|]/g, "").replace(/\s+/g, " ").trim();
  const partes = [limpo(titulo), limpo(autor), "UnLibrary"].filter(Boolean);
  return partes.join(" - ") + "." + formato;
}



export default async function handler(req, res) {
  const slug = String(req.query.livro || "");
  const formato = String(req.query.formato || "").toLowerCase();
  if (!/^[a-z0-9][a-z0-9-]*$/.test(slug) || !["epub", "pdf"].includes(formato)) {
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    res.status(400).send("Não reconheci esse pedido de download. Volta pra página do livro e tenta de novo.");
    return;
  }
  const origem = "https://" + (req.headers["x-forwarded-host"] || req.headers.host);
  try {
    const catalogo = await (await fetch(origem + "/catalogo-leve.json",
      { signal: AbortSignal.timeout(10000) })).json();
    const livro = catalogo.find((l) => l.slug === slug);
    if (!livro) {
      res.setHeader("Content-Type", "text/plain; charset=utf-8");
      res.status(404).send("Esse livro não está no acervo da UnLibrary. Confere o endereço ou busca pelo título no acervo.");
      return;
    }
    const arquivo = await fetch(origem + "/edicoes/" + slug + "-modernizado." + formato,
      { signal: AbortSignal.timeout(30000) });
    if (!arquivo.ok) {
      res.setHeader("Content-Type", "text/plain; charset=utf-8");
      res.status(404).send("O arquivo deste livro não está disponível pra baixar agora. Dá pra ler aqui no navegador enquanto isso.");
      return;
    }
    let corpo = Buffer.from(await arquivo.arrayBuffer());
    try {
      const capaResp = await fetch(origem + "/edicoes/" + slug + "-capa.jpg",
        { signal: AbortSignal.timeout(10000) });
      const capa = capaResp.ok ? Buffer.from(await capaResp.arrayBuffer()) : null;
      corpo = formato === "pdf"
        ? corrigirPdfNaEntrega(corpo, capa, livro.titulo, livro.autor)
        : trocarCapaEpub(corpo, capa);
    } catch { /* capa é melhoria, nunca motivo pra falhar o download */ }
    const nome = nomeBonito(livro.titulo, livro.autor, formato);
    res.setHeader("Content-Type", formato === "pdf" ? "application/pdf" : "application/epub+zip");
    res.setHeader("Content-Disposition",
      "attachment; filename=\"" + nome.replace(/[^\x20-\x7e]/g, "") +
      "\"; filename*=UTF-8''" + encodeURIComponent(nome));
    res.setHeader("Content-Length", corpo.length);
    res.setHeader("Cache-Control", "public, max-age=3600, s-maxage=86400");
    if (req.method === "HEAD") { res.status(200).end(); return; }
    res.status(200).send(corpo);
  } catch (e) {
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    res.status(502).send("Não deu pra preparar seu download agora. Tenta de novo em instantes — o livro continua aqui, inteiro.");
  }
}
