// Listagem completa da biblioteca Kindle: comprados E importados.
//
// A kindle-api-ts 0.2.0 so pede contentType "Ebook" na categoria
// "booksAll" — documento pessoal (o que a pessoa enviou pro Kindle,
// inclusive os EPUBs da UnLibrary) e outro tipo, "KindlePDoc", e
// ficava de fora. Aqui a gente usa os cookies que a biblioteca ja
// sabe trocar e pede os dois tipos no mesmo endpoint que ela usa,
// com paginacao. Se a categoria de documentos nao responder, cai
// pro endpoint antigo de propriedade, que tambem conhece KindlePDoc.

const UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";
const PAGINA = 50;
const TETO = 2000;

function decodificarEntidades(texto) {
  return String(texto || "")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)));
}

// Titulo de documento pessoal costuma vir do nome do arquivo:
// "Dom Casmurro - UnLibrary.epub" tem que casar com "Dom Casmurro".
export function limparTituloImportado(titulo) {
  return decodificarEntidades(titulo)
    .replace(/\.(epub|pdf|mobi|azw3?|docx?|txt)$/i, "")
    .replace(/\s*[-–—]\s*UnLibrary\s*$/i, "")
    .replace(/_/g, " ")
    .trim();
}

function autoresDe(item) {
  const creditados = (item.bookProducerDetails || [])
    .filter(p => p && p.role === "author" && p.name && p.name.trim())
    .map(p => p.name.trim());
  if (creditados.length) return creditados;
  const bruto = item.authors || item.author || "";
  return decodificarEntidades(bruto).split(/[,;]/).map(n => n.trim()).filter(Boolean);
}

function adquiridoDe(item) {
  if (item.acquiredTime) {
    const d = new Date(item.acquiredTime);
    if (!Number.isNaN(d.getTime())) return d;
  }
  if (item.acquiredDate) {
    const d = new Date(item.acquiredDate);
    if (!Number.isNaN(d.getTime())) return d;
  }
  return undefined;
}

export function tituloDe(item, importado) {
  const tituloBruto = decodificarEntidades(item.title || "").trim();
  return {
    asin: String(item.asin || ""),
    title: importado ? limparTituloImportado(tituloBruto) : tituloBruto,
    authors: autoresDe(item),
    coverUrl: typeof item.productImage === "string" && item.productImage ? item.productImage : undefined,
    readStatus: item.readStatus === "READ" ? "READ" : "UNKNOWN",
    originType: importado ? "KindlePDoc" : (item.originType || "Unknown"),
    category: item.udlCategory || item.category || (importado ? "KindlePDoc" : "Unknown"),
    acquiredAt: adquiridoDe(item),
    importado: !!importado,
  };
}

function erroTipo(kind, mensagem) {
  const err = new Error(mensagem);
  err.kind = kind;
  return err;
}

async function csrfDaPagina(origem, headers, buscar) {
  const r = await buscar(origem + "/hz/mycd/digital-console/contentlist/booksAll/dateDsc/", { headers });
  if (!r.ok) throw erroTipo("http", "Content list failed: " + r.status);
  if (r.url && r.url.includes("/ap/signin")) throw erroTipo("cookie-exchange", "Amazon asked to sign in again");
  const html = await r.text();
  const token = (html.match(/csrfToken\s*=\s*["']([^"']+)["']/) || [])[1]
    || (html.match(/name=["']csrfToken["'][^>]*value=["']([^"']+)["']/) || [])[1];
  if (!token) throw erroTipo("csrf-missing", "No CSRF token on the content list page");
  return token;
}

async function paginaAjax(origem, headers, csrfToken, contentType, categoria, startIndex, buscar) {
  const entrada = {
    contentType,
    itemStatusList: ["Active"],
    showSharedContent: true,
    fetchCriteria: {
      sortOrder: "DESCENDING", sortIndex: "DATE",
      startIndex, batchSize: PAGINA, totalContentCount: -1,
    },
    surfaceType: "LargeDesktop",
  };
  if (categoria) entrada.contentCategoryReference = categoria;
  const corpo = new URLSearchParams({
    activity: "GetContentOwnershipData",
    activityInput: JSON.stringify(entrada),
    csrfToken,
  });
  const r = await buscar(origem + "/hz/mycd/digital-console/ajax", {
    method: "POST",
    headers: { ...headers, "Content-Type": "application/x-www-form-urlencoded" },
    body: corpo.toString(),
  });
  if (!r.ok) throw erroTipo("http", "Content ownership failed: " + r.status);
  const dados = await r.json().catch(() => null);
  const bloco = dados && dados.GetContentOwnershipData;
  if (!bloco || !Array.isArray(bloco.items)) throw erroTipo("unexpected-shape", "Content ownership answered without items");
  return { items: bloco.items, total: typeof bloco.numberOfItems === "number" ? bloco.numberOfItems : null };
}

async function coletarAjax(origem, headers, csrfToken, contentType, categoria, buscar) {
  const itens = [];
  for (let start = 0; start < TETO; start += PAGINA) {
    const pagina = await paginaAjax(origem, headers, csrfToken, contentType, categoria, start, buscar);
    itens.push(...pagina.items);
    if (pagina.items.length < PAGINA) break;
    if (pagina.total !== null && itens.length >= pagina.total) break;
  }
  return itens.slice(0, TETO);
}

// Endpoint antigo de propriedade: conhece KindlePDoc com lote curto.
async function coletarAntigo(origem, headers, csrfToken, buscar) {
  const itens = [];
  const lote = 18;
  for (let start = 0; start < TETO; start += lote) {
    const payload = {
      param: {
        OwnershipData: {
          sortOrder: "DESCENDING", sortIndex: "DATE",
          startIndex: start, batchSize: lote,
          contentType: "KindlePDoc", itemStatus: ["Active"],
          isExtendedMYK: false,
        },
      },
    };
    const corpo = new URLSearchParams({ data: JSON.stringify(payload), csrfToken });
    const r = await buscar(origem + "/hz/mycd/ajax", {
      method: "POST",
      headers: { ...headers, "Content-Type": "application/x-www-form-urlencoded" },
      body: corpo.toString(),
    });
    if (!r.ok) throw erroTipo("http", "OwnershipData failed: " + r.status);
    const dados = await r.json().catch(() => null);
    const bloco = dados && dados.OwnershipData;
    if (!bloco || !Array.isArray(bloco.items)) throw erroTipo("unexpected-shape", "OwnershipData answered without items");
    itens.push(...bloco.items);
    if (!bloco.hasMoreItems || bloco.items.length < lote) break;
  }
  return itens.slice(0, TETO);
}

// lib: kindle-api-ts ja com o locale Brasil registrado.
// Devolve { titulos, importados, importadosOk }.
export async function listarBibliotecaCompleta(lib, credenciais, buscar = fetch) {
  const config = (lib.KINDLE_LOCALES || {})[credenciais.locale] || {};
  const origem = "https://www.amazon." + (config.domain || "com.br");
  const cookies = await lib.websiteCookies(credenciais);
  const headers = { Cookie: lib.cookieHeaderOf(cookies), "User-Agent": UA };
  const csrfToken = await csrfDaPagina(origem, headers, buscar);

  const comprados = await coletarAjax(origem, headers, csrfToken, "Ebook", "booksAll", buscar);

  let importadosBrutos = null;
  for (const categoria of ["pdocsAll", "pdocs", "docsAll"]) {
    try {
      const itens = await coletarAjax(origem, headers, csrfToken, "KindlePDoc", categoria, buscar);
      if (itens.length) { importadosBrutos = itens; break; }
      if (importadosBrutos === null) importadosBrutos = itens;
    } catch { /* tenta a proxima categoria */ }
  }
  if (!importadosBrutos || !importadosBrutos.length) {
    try {
      const itens = await coletarAntigo(origem, headers, csrfToken, buscar);
      if (itens.length || importadosBrutos === null) importadosBrutos = itens;
    } catch { /* sem importados desta vez: comprados nao caem junto */ }
  }

  const vistos = new Set();
  const titulos = [];
  for (const item of comprados) {
    const t = tituloDe(item, false);
    if (!t.asin || vistos.has(t.asin)) continue;
    vistos.add(t.asin);
    titulos.push(t);
  }
  let importados = 0;
  for (const item of importadosBrutos || []) {
    const t = tituloDe(item, true);
    if (!t.asin || vistos.has(t.asin)) continue;
    vistos.add(t.asin);
    titulos.push(t);
    importados++;
  }
  return { titulos, importados, importadosOk: importadosBrutos !== null };
}
