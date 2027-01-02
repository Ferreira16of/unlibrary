/* UnLibrary — capa da casa dentro do arquivo entregue.
   Os EPUB/PDF guardados nasceram com a capa ilustrada antiga; a capa
   atual do site (padrão da casa, só a cor varia) entra na entrega,
   sem regenerar nem re-subir o acervo inteiro. Se qualquer passo
   falhar, devolve o arquivo como estava: download nunca quebra
   por causa da capa. */
import zlib from "node:zlib";

/* ---------- EPUB (zip) ---------- */

function lerZip(buffer) {
  // acha o fim do diretório central
  let eocd = -1;
  for (let i = buffer.length - 22; i >= 0 && i >= buffer.length - 66000; i--) {
    if (buffer.readUInt32LE(i) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) return null;
  const total = buffer.readUInt16LE(eocd + 10);
  let pos = buffer.readUInt32LE(eocd + 16);
  const entradas = [];
  for (let n = 0; n < total; n++) {
    if (buffer.readUInt32LE(pos) !== 0x02014b50) return null;
    const metodo = buffer.readUInt16LE(pos + 10);
    const tamanhoComp = buffer.readUInt32LE(pos + 20);
    const nomeLen = buffer.readUInt16LE(pos + 28);
    const extraLen = buffer.readUInt16LE(pos + 30);
    const comentarioLen = buffer.readUInt16LE(pos + 32);
    const offsetLocal = buffer.readUInt32LE(pos + 42);
    const nome = buffer.toString("utf8", pos + 46, pos + 46 + nomeLen);
    // dados no cabeçalho local
    if (buffer.readUInt32LE(offsetLocal) !== 0x04034b50) return null;
    const nomeLocalLen = buffer.readUInt16LE(offsetLocal + 26);
    const extraLocalLen = buffer.readUInt16LE(offsetLocal + 28);
    const inicioDados = offsetLocal + 30 + nomeLocalLen + extraLocalLen;
    const comprimido = buffer.subarray(inicioDados, inicioDados + tamanhoComp);
    let dados;
    if (metodo === 0) dados = Buffer.from(comprimido);
    else if (metodo === 8) dados = zlib.inflateRawSync(comprimido);
    else return null;
    entradas.push({ nome, dados });
    pos += 46 + nomeLen + extraLen + comentarioLen;
  }
  return entradas;
}

const TABELA_CRC = (() => {
  const t = new Int32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c;
  }
  return t;
})();

function crc32(buffer) {
  let c = 0xffffffff;
  for (let i = 0; i < buffer.length; i++) {
    c = TABELA_CRC[(c ^ buffer[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function montarZip(entradas) {
  const partes = [];
  const central = [];
  let offset = 0;
  for (const { nome, dados } of entradas) {
    const nomeBuf = Buffer.from(nome, "utf8");
    const semCompressao = nome === "mimetype";
    const corpo = semCompressao ? dados : zlib.deflateRawSync(dados, { level: 9 });
    const crc = crc32(dados);
    const local = Buffer.alloc(30);
    local.writeUInt32LE(0x04034b50, 0);
    local.writeUInt16LE(20, 4);
    local.writeUInt16LE(0x0800, 6); // nome em UTF-8
    local.writeUInt16LE(semCompressao ? 0 : 8, 8);
    local.writeUInt32LE(crc, 14);
    local.writeUInt32LE(corpo.length, 18);
    local.writeUInt32LE(dados.length, 22);
    local.writeUInt16LE(nomeBuf.length, 26);
    partes.push(local, nomeBuf, corpo);

    const cab = Buffer.alloc(46);
    cab.writeUInt32LE(0x02014b50, 0);
    cab.writeUInt16LE(20, 4);
    cab.writeUInt16LE(20, 6);
    cab.writeUInt16LE(0x0800, 8);
    cab.writeUInt16LE(semCompressao ? 0 : 8, 10);
    cab.writeUInt32LE(crc, 16);
    cab.writeUInt32LE(corpo.length, 20);
    cab.writeUInt32LE(dados.length, 24);
    cab.writeUInt16LE(nomeBuf.length, 28);
    cab.writeUInt32LE(offset, 42);
    central.push(cab, nomeBuf);
    offset += 30 + nomeBuf.length + corpo.length;
  }
  const inicioCentral = offset;
  let tamanhoCentral = 0;
  for (const p of central) tamanhoCentral += p.length;
  const fim = Buffer.alloc(22);
  fim.writeUInt32LE(0x06054b50, 0);
  fim.writeUInt16LE(entradas.length, 8);
  fim.writeUInt16LE(entradas.length, 10);
  fim.writeUInt32LE(tamanhoCentral, 12);
  fim.writeUInt32LE(inicioCentral, 16);
  return Buffer.concat([...partes, ...central, fim]);
}

export function trocarCapaEpub(buffer, capaJpeg) {
  try {
    if (!capaJpeg || capaJpeg.length < 1000) return buffer;
    const entradas = lerZip(buffer);
    if (!entradas) return buffer;
    let trocou = false;
    for (const e of entradas) {
      if (/(^|\/)capa\.jpg$/i.test(e.nome) || /(^|\/)cover\.jpg$/i.test(e.nome)) {
        e.dados = capaJpeg;
        trocou = true;
      }
    }
    if (!trocou) return buffer;
    // mimetype primeiro, como manda o formato EPUB
    entradas.sort((a, b) => (a.nome === "mimetype" ? -1 : b.nome === "mimetype" ? 1 : 0));
    return montarZip(entradas);
  } catch {
    return buffer;
  }
}

/* ---------- PDF (atualização incremental) ---------- */

function escaparPDF(texto) {
  const trocas = { "—": "-", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "..." };
  let saida = "";
  for (const ch of String(texto)) {
    if (trocas[ch]) saida += trocas[ch];
    else if (ch.codePointAt(0) <= 255) saida += ch;
  }
  return saida.replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
}

/* Acrescenta, numa atualização incremental: a capa nova redefinindo o
   objeto de imagem, o Catalog que faltava e o Info com título certo. */
export function corrigirPdfNaEntrega(buffer, capaJpeg, titulo, autor) {
  try {
    const texto = buffer.toString("latin1");
    const trailer = texto.match(/trailer\n<< \/Size (\d+) \/Root (\d+) 0 R \/Info \d+ 0 R >>\nstartxref\n(\d+)/);
    if (!trailer) return buffer;
    const size = Number(trailer[1]), paginas = trailer[2], prev = trailer[3];
    const catalogo = size, info = size + 1;

    const objetos = []; // {numero, corpo:Buffer}
    // capa: acha o objeto de imagem atual (1600x2400, DCTDecode)
    const img = texto.match(/(\d+) 0 obj\n<< \/Type \/XObject \/Subtype \/Image \/Width (\d+) \/Height (\d+) [^>]*\/Filter \/DCTDecode \/Length \d+ >>/);
    if (img && capaJpeg && capaJpeg.length > 1000) {
      const cabeca = Buffer.from(
        img[1] + " 0 obj\n<< /Type /XObject /Subtype /Image /Width " + img[2] +
        " /Height " + img[3] + " /ColorSpace /DeviceRGB /BitsPerComponent 8" +
        " /Filter /DCTDecode /Length " + capaJpeg.length + " >>\nstream\n", "latin1");
      objetos.push({ numero: Number(img[1]),
                     corpo: Buffer.concat([cabeca, capaJpeg, Buffer.from("\nendstream\nendobj\n", "latin1")]) });
    }
    objetos.push({ numero: catalogo, corpo: Buffer.from(
      catalogo + " 0 obj\n<< /Type /Catalog /Pages " + paginas + " 0 R /Lang (pt-BR) >>\nendobj\n", "latin1") });
    objetos.push({ numero: info, corpo: Buffer.from(
      info + " 0 obj\n<< /Title (" + escaparPDF(titulo + " - " + autor + " - UnLibrary") +
      ") /Author (" + escaparPDF(autor) +
      ") /Subject (" + escaparPDF("Edição UnLibrary com a ortografia atual") +
      ") /Creator (UnLibrary) /Producer (UnLibrary) >>\nendobj\n", "latin1") });

    let extra = Buffer.from("\n", "latin1");
    const offsets = [];
    for (const o of objetos) {
      offsets.push({ numero: o.numero, offset: buffer.length + extra.length });
      extra = Buffer.concat([extra, o.corpo]);
    }
    const xrefPos = buffer.length + extra.length;
    let xref = "xref\n";
    const ordenados = [...offsets].sort((a, b) => a.numero - b.numero);
    let i = 0;
    while (i < ordenados.length) {
      let j = i;
      while (j + 1 < ordenados.length && ordenados[j + 1].numero === ordenados[j].numero + 1) j++;
      xref += ordenados[i].numero + " " + (j - i + 1) + "\n";
      for (let k = i; k <= j; k++) {
        xref += String(ordenados[k].offset).padStart(10, "0") + " 00000 n \n";
      }
      i = j + 1;
    }
    xref += "trailer\n<< /Size " + (info + 1) + " /Root " + catalogo +
      " 0 R /Info " + info + " 0 R /Prev " + prev + " >>\nstartxref\n" + xrefPos + "\n%%EOF";
    return Buffer.concat([buffer, extra, Buffer.from(xref, "latin1")]);
  } catch {
    return buffer;
  }
}
