/* UnLibrary — audiência agregada, sem rastrear pessoa.
   O navegador manda só o nome da rota. Dispositivo/navegador/sistema saem
   do User-Agent aqui no servidor; país/região/cidade vêm dos headers de
   geolocalização da Vercel. O IP nunca é lido, guardado nem repassado:
   o que vai pro banco é um contador por dia + essas categorias. */
const SUPABASE_URL = "https://ysfpkfqoxuzykftohzpg.supabase.co";
const SUPABASE_KEY = "sb_publishable_dX50EJ1g8dDOIUnXpt5ZMQ_GOrvXbIQ";
const ROTAS = ["inicio", "acervo", "livro", "ler", "estante", "conta",
  "colecoes", "colecao", "autor", "paises", "sobre", "listas", "lista",
  "pedidos", "leitor", "grupos", "grupo"];

function lerUserAgent(ua) {
  const texto = String(ua || "");
  const dispositivo = /iPad|Tablet|PlayBook|Silk/i.test(texto) ||
    (/Android/i.test(texto) && !/Mobile/i.test(texto)) ? "tablet"
    : /Mobi|iPhone|iPod|Android|Windows Phone/i.test(texto) ? "celular"
    : texto ? "computador" : "outro";
  const navegador = /SamsungBrowser/i.test(texto) ? "Samsung Internet"
    : /Edg\//i.test(texto) ? "Edge"
    : /OPR\/|Opera/i.test(texto) ? "Opera"
    : /Firefox\//i.test(texto) ? "Firefox"
    : /Chrome\/|Chromium\//i.test(texto) ? "Chrome"
    : /Safari\//i.test(texto) ? "Safari" : "Outro";
  const sistema = /Android/i.test(texto) ? "Android"
    : /iPhone|iPad|iPod/i.test(texto) ? "iOS"
    : /Windows/i.test(texto) ? "Windows"
    : /Mac OS X|Macintosh/i.test(texto) ? "macOS"
    : /CrOS/i.test(texto) ? "ChromeOS"
    : /Linux/i.test(texto) ? "Linux" : "Outro";
  return { dispositivo, navegador, sistema };
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") { res.status(405).json({ ok: false }); return; }
  let corpo = req.body;
  if (typeof corpo === "string") { try { corpo = JSON.parse(corpo); } catch { corpo = {}; } }
  const rota = ROTAS.includes(corpo && corpo.rota) ? corpo.rota : "outra";
  const { dispositivo, navegador, sistema } = lerUserAgent(req.headers["user-agent"]);
  const decodificar = valor => {
    try { return decodeURIComponent(String(valor || "")).trim().slice(0, 80); }
    catch { return String(valor || "").trim().slice(0, 80); }
  };
  try {
    await fetch(SUPABASE_URL + "/rest/v1/rpc/registrar_audiencia", {
      method: "POST",
      headers: { apikey: SUPABASE_KEY, Authorization: "Bearer " + SUPABASE_KEY,
        "Content-Type": "application/json" },
      body: JSON.stringify({
        p_rota: rota, p_dispositivo: dispositivo, p_navegador: navegador,
        p_sistema: sistema,
        p_pais: decodificar(req.headers["x-vercel-ip-country"]),
        p_regiao: decodificar(req.headers["x-vercel-ip-country-region"]),
        p_cidade: decodificar(req.headers["x-vercel-ip-city"]),
      }),
    });
  } catch { /* audiência nunca pode quebrar a visita */ }
  res.status(204).end();
};
