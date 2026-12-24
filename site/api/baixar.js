/* UnLibrary — download com nome de gente e metadados certos.
   O arquivo no servidor tem nome de slug (1984-modernizado.pdf);
   quem baixa recebe "1984 - George Orwell - UnLibrary.pdf".
   No PDF, o título interno (o que o leitor mostra no cabeçalho)
   também é corrigido na entrega, sem regenerar o acervo. */

function nomeBonito(titulo, autor, formato) {
  const limpo = (s) => String(s || "").replace(/[\\/:*?"<>|]/g, "").replace(/\s+/g, " ").trim();
  const partes = [limpo(titulo), limpo(autor), "UnLibrary"].filter(Boolean);
  return partes.join(" - ") + "." + formato;
}

function escaparPDF(texto) {
  const trocas = { "—": "-", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "..." };
  let saida = "";
  for (const ch of String(texto)) {
    if (trocas[ch]) saida += trocas[ch];
    else if (ch.codePointAt(0) <= 255) saida += ch;
  }
  return saida.replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
}

/* Os PDFs da casa nasceram sem objeto Catalog (Root apontando direto
   pras páginas) e com título interno feio. Na entrega, uma atualização
   incremental acrescenta Catalog + Info certos, sem regenerar o acervo. */
function corrigirMetadadosPDF(buffer, titulo, autor) {
  const texto = buffer.toString("latin1");
  const trailer = texto.match(/trailer\n<< \/Size (\d+) \/Root (\d+) 0 R \/Info \d+ 0 R >>\nstartxref\n(\d+)/);
  if (!trailer) return buffer;
  const size = Number(trailer[1]), paginas = trailer[2], prev = trailer[3];
  const catalogo = size, info = size + 1;
  let extra = "\n" + catalogo + " 0 obj\n<< /Type /Catalog /Pages " + paginas +
    " 0 R /Lang (pt-BR) >>\nendobj\n";
  const offCatalogo = buffer.length + 1;
  extra += info + " 0 obj\n<< /Title (" + escaparPDF(titulo + " - " + autor + " - UnLibrary") +
    ") /Author (" + escaparPDF(autor) +
    ") /Subject (" + escaparPDF("Edição UnLibrary com a ortografia atual") +
    ") /Creator (UnLibrary) /Producer (UnLibrary) >>\nendobj\n";
  const offInfo = buffer.length + extra.indexOf(info + " 0 obj");
  const xrefPos = buffer.length + extra.length;
  extra += "xref\n" + catalogo + " 2\n" +
    String(offCatalogo).padStart(10, "0") + " 00000 n \n" +
    String(offInfo).padStart(10, "0") + " 00000 n \n";
  extra += "trailer\n<< /Size " + (info + 1) + " /Root " + catalogo +
    " 0 R /Info " + info + " 0 R /Prev " + prev + " >>\nstartxref\n" + xrefPos + "\n%%EOF";
  return Buffer.concat([buffer, Buffer.from(extra, "latin1")]);
}

export default async function handler(req, res) {
  const slug = String(req.query.livro || "");
  const formato = String(req.query.formato || "").toLowerCase();
  if (!/^[a-z0-9][a-z0-9-]*$/.test(slug) || !["epub", "pdf"].includes(formato)) {
    res.status(400).send("Pedido inválido.");
    return;
  }
  const origem = "https://" + (req.headers["x-forwarded-host"] || req.headers.host);
  try {
    const catalogo = await (await fetch(origem + "/catalogo-leve.json")).json();
    const livro = catalogo.find((l) => l.slug === slug);
    if (!livro) { res.status(404).send("Livro não encontrado."); return; }
    const arquivo = await fetch(origem + "/edicoes/" + slug + "-modernizado." + formato);
    if (!arquivo.ok) { res.status(404).send("Arquivo não encontrado."); return; }
    let corpo = Buffer.from(await arquivo.arrayBuffer());
    if (formato === "pdf") corpo = corrigirMetadadosPDF(corpo, livro.titulo, livro.autor);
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
    res.status(502).send("Não deu pra preparar o download agora. Tenta de novo em instantes.");
  }
}
