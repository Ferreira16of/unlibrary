/* UnLibrary — PDF formatado gerado na hora a partir do texto do
   Project Gutenberg. O navegador nao consegue buscar o texto direto
   (sem CORS na fonte), entao esta funcao busca no servidor, monta o
   PDF com capa, capitulos e numeracao, e devolve como download. */
import zlib from "node:zlib";

function limparTextoBruto(bruto) {
  let texto = bruto.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
  const inicio = texto.search(/\*\*\* START OF (THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n/i);
  if (inicio >= 0) texto = texto.slice(texto.indexOf("\n", inicio) + 1);
  const fim = texto.search(/\*\*\* END OF (THE|THIS) PROJECT GUTENBERG EBOOK/i);
  if (fim >= 0) texto = texto.slice(0, fim);
  return texto.trim();
}

/* Paragrafos: linhas quebradas do .txt viram texto corrido de novo. */
function paragrafos(texto) {
  return texto.split(/\n\s*\n/).map(bloco => {
    const linhas = bloco.split("\n").map(l => l.trim()).filter(Boolean);
    if (!linhas.length) return null;
    const junto = linhas.join(" ").replace(/\s+/g, " ").trim();
    const ehTitulo =
      linhas.length <= 2 && junto.length <= 70 &&
      (/^(cap[ií]tulo|chapter|parte|livro|pr[oó]logo|ep[ií]logo|introdu[cç][aã]o)\b/i.test(junto) ||
       (junto === junto.toUpperCase() && /[A-ZÀ-Ú]/.test(junto) && junto.length >= 3));
    return { texto: junto, titulo: ehTitulo };
  }).filter(Boolean);
}

function quebrarLinhas(texto, maximo) {
  const palavras = texto.split(" ");
  const linhas = [];
  let atual = "";
  for (const palavra of palavras) {
    if ((atual + " " + palavra).trim().length > maximo && atual) {
      linhas.push(atual);
      atual = palavra;
    } else {
      atual = (atual + " " + palavra).trim();
    }
  }
  if (atual) linhas.push(atual);
  return linhas;
}

/* WinAnsi: acentos do portugues cabem; o resto vira equivalente simples. */
function paraWinAnsi(texto) {
  const trocas = { "—": "-", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'",
    "…": "...", "«": '"', "»": '"', "•": "-", " ": " " };
  let saida = "";
  for (const ch of texto) {
    if (trocas[ch]) saida += trocas[ch];
    else if (ch.codePointAt(0) <= 255) saida += ch;
    else saida += "";
  }
  return saida;
}
function escaparPDF(texto) {
  return paraWinAnsi(texto).replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
}

function montarPDF(titulo, autor, blocos) {
  const LARGURA = 595, ALTURA = 842, MARGEM = 72;
  const paginas = [];

  /* Capa */
  const capa = [
    "BT /F2 13 Tf 0.54 0.35 0.07 rg " + MARGEM + " " + (ALTURA - 150) + " Td (UNLIBRARY) Tj ET",
    "0.54 0.35 0.07 RG 1.2 w " + MARGEM + " " + (ALTURA - 168) + " m " + (MARGEM + 64) + " " + (ALTURA - 168) + " l S",
  ];
  let y = ALTURA - 260;
  for (const linha of quebrarLinhas(titulo, 26)) {
    capa.push("BT /F1 34 Tf 0.12 0.12 0.10 rg " + MARGEM + " " + y + " Td (" + escaparPDF(linha) + ") Tj ET");
    y -= 42;
  }
  if (autor) {
    capa.push("BT /F3 17 Tf 0.35 0.34 0.30 rg " + MARGEM + " " + (y - 18) + " Td (" + escaparPDF(autor) + ") Tj ET");
  }
  capa.push("BT /F3 11 Tf 0.45 0.44 0.40 rg " + MARGEM + " 110 Td (Texto do Project Gutenberg, formatado pela UnLibrary.) Tj ET");
  paginas.push(capa.join("\n"));

  /* Corpo */
  let pagina = [], cursorY = ALTURA - MARGEM;
  const rodape = numero =>
    "BT /F3 9.5 Tf 0.45 0.44 0.40 rg " + MARGEM + " 44 Td (" +
    escaparPDF(titulo) + "  -  " + numero + ") Tj ET";
  const fecharPagina = () => {
    pagina.push(rodape(paginas.length + 1));
    paginas.push(pagina.join("\n"));
    pagina = []; cursorY = ALTURA - MARGEM;
  };
  for (const bloco of blocos) {
    if (bloco.titulo) {
      if (cursorY < ALTURA - MARGEM - 40) { cursorY -= 22; }
      if (cursorY < 150) fecharPagina();
      for (const linha of quebrarLinhas(bloco.texto, 44)) {
        pagina.push("BT /F1 17 Tf 0.12 0.12 0.10 rg " + MARGEM + " " + cursorY + " Td (" + escaparPDF(linha) + ") Tj ET");
        cursorY -= 23;
      }
      cursorY -= 10;
      continue;
    }
    for (const linha of quebrarLinhas(bloco.texto, 86)) {
      if (cursorY < 84) fecharPagina();
      pagina.push("BT /F3 11.5 Tf 0.14 0.14 0.12 rg " + MARGEM + " " + cursorY + " Td (" + escaparPDF(linha) + ") Tj ET");
      cursorY -= 16.5;
    }
    cursorY -= 8;
  }
  if (pagina.length) fecharPagina();

  /* Objetos do PDF */
  const objetos = [];
  const adicionar = conteudo => { objetos.push(conteudo); return objetos.length; };
  const fonteTitulo = adicionar("<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold /Encoding /WinAnsiEncoding >>");
  const fonteRotulo = adicionar("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>");
  const fonteCorpo = adicionar("<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >>");
  const idsPaginas = [];
  const paginasPlaceholder = adicionar("");
  for (const conteudo of paginas) {
    const comprimido = zlib.deflateSync(Buffer.from(conteudo, "latin1"));
    const fluxo = adicionar({ fluxo: comprimido });
    const paginaId = adicionar(
      "<< /Type /Page /Parent " + paginasPlaceholder + " 0 R /MediaBox [0 0 " + LARGURA + " " + ALTURA + "] " +
      "/Resources << /Font << /F1 " + fonteTitulo + " 0 R /F2 " + fonteRotulo + " 0 R /F3 " + fonteCorpo + " 0 R >> >> " +
      "/Contents " + fluxo + " 0 R >>");
    idsPaginas.push(paginaId);
  }
  objetos[paginasPlaceholder - 1] =
    "<< /Type /Pages /Kids [" + idsPaginas.map(id => id + " 0 R").join(" ") + "] /Count " + idsPaginas.length + " >>";
  const catalogo = adicionar("<< /Type /Catalog /Pages " + paginasPlaceholder + " 0 R >>");
  const info = adicionar("<< /Title (" + escaparPDF(titulo) + ") /Author (" + escaparPDF(autor || "") +
    ") /Creator (UnLibrary) >>");

  const partes = [Buffer.from("%PDF-1.4\n%\xe2\xe3\xcf\xd3\n", "latin1")];
  const deslocamentos = [0];
  let tamanho = partes[0].length;
  objetos.forEach((objeto, indice) => {
    deslocamentos.push(tamanho);
    let cabeca, corpo, rabo;
    if (objeto && objeto.fluxo) {
      cabeca = Buffer.from((indice + 1) + " 0 obj\n<< /Length " + objeto.fluxo.length + " /Filter /FlateDecode >>\nstream\n", "latin1");
      corpo = objeto.fluxo;
      rabo = Buffer.from("\nendstream\nendobj\n", "latin1");
    } else {
      cabeca = Buffer.from((indice + 1) + " 0 obj\n" + objeto + "\nendobj\n", "latin1");
      corpo = Buffer.alloc(0); rabo = Buffer.alloc(0);
    }
    partes.push(cabeca, corpo, rabo);
    tamanho += cabeca.length + corpo.length + rabo.length;
  });
  let xref = "xref\n0 " + (objetos.length + 1) + "\n0000000000 65535 f \n";
  for (let i = 1; i <= objetos.length; i++) {
    xref += String(deslocamentos[i]).padStart(10, "0") + " 00000 n \n";
  }
  xref += "trailer\n<< /Size " + (objetos.length + 1) + " /Root " + catalogo + " 0 R /Info " + info +
    " 0 R >>\nstartxref\n" + tamanho + "\n%%EOF";
  partes.push(Buffer.from(xref, "latin1"));
  return Buffer.concat(partes);
}

export default async function handler(req, res) {
  const url = new URL(req.url, "https://unlibrary.local");
  const id = (url.searchParams.get("id") || "").trim();
  if (!/^\d{1,7}$/.test(id)) {
    res.statusCode = 400;
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    return res.end("Não reconheci esse pedido. Volta pra página do livro e tenta de novo.");
  }
  const titulo = (url.searchParams.get("titulo") || "Livro " + id).slice(0, 140);
  const autor = (url.searchParams.get("autor") || "").slice(0, 100);
  const fontes = [
    "https://www.gutenberg.org/files/" + id + "/" + id + "-0.txt",
    "https://www.gutenberg.org/cache/epub/" + id + "/pg" + id + ".txt",
    "https://www.gutenberg.org/files/" + id + "/" + id + "-8.txt",
  ];
  let bruto = null;
  for (const fonte of fontes) {
    try {
      const controle = new AbortController();
      const relogio = setTimeout(() => controle.abort(), 20000);
      const resposta = await fetch(fonte, {
        signal: controle.signal,
        headers: { "User-Agent": "UnLibrary/1.0" },
      });
      clearTimeout(relogio);
      if (resposta.ok) {
        const tamanho = Number(resposta.headers.get("content-length") || 0);
        if (tamanho > 12 * 1024 * 1024) continue;
        bruto = await resposta.text();
        if (bruto.length > 12 * 1024 * 1024) { bruto = null; continue; }
        break;
      }
    } catch (e) { /* tenta a proxima fonte */ }
  }
  if (!bruto) {
    res.statusCode = 502;
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    return res.end("Não deu pra preparar este PDF agora. Tenta de novo em instantes.");
  }
  const blocos = paragrafos(limparTextoBruto(bruto));
  if (!blocos.length) {
    res.statusCode = 502;
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    return res.end("Não consegui preparar o texto deste livro agora. Dá pra ler aqui no navegador enquanto isso.");
  }
  const pdf = montarPDF(titulo, autor, blocos);
  const nomeArquivo = titulo.normalize("NFD").replace(/[̀-ͯ]/g, "")
    .replace(/[^a-zA-Z0-9]+/g, "-").replace(/^-+|-+$/g, "").toLowerCase() || ("livro-" + id);
  res.statusCode = 200;
  res.setHeader("Content-Type", "application/pdf");
  res.setHeader("Content-Disposition", 'attachment; filename="' + nomeArquivo + '.pdf"');
  res.setHeader("Content-Length", pdf.length);
  res.setHeader("Cache-Control", "public, max-age=86400, s-maxage=604800, stale-while-revalidate=86400");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.end(pdf);
};
