// Disponibilidade do @ (username) — cadastro e conta.
// Responde só livre/ocupado: nunca email, nunca quem é o dono.
// A consulta de verdade é a função apelido_disponivel no banco
// (executável só pela service_role); aqui na frente vai o limite
// de consultas por IP pra ninguém varrer nomes em massa.
const SUPA_URL = process.env.SUPABASE_URL || "https://ysfpkfqoxuzykftohzpg.supabase.co";

const RESERVADOS = new Set([
  "admin", "administrador", "administracao", "unlibrary", "suporte", "support",
  "ajuda", "help", "sistema", "system", "root", "moderador", "moderacao",
  "moderator", "oficial", "official", "equipe", "team", "contato",
  "atendimento", "biblioteca", "leitor", "leitores", "grupos", "grupo",
  "conta", "entrar", "criar-conta", "cadastro", "login", "livro", "livros",
  "acervo", "estante", "kindle", "autor", "autores", "genero", "generos",
  "trilha", "trilhas", "sobre", "termos", "privacidade", "api", "www",
  "mail", "email", "noreply", "no-reply", "postmaster", "abuse", "security",
  "seguranca", "null", "undefined", "anonimo", "anonymous", "usuario",
  "user", "users", "perfil", "perfis", "comunidade", "novidades", "aviso",
  "avisos", "push", "webhook", "cron", "vercel", "supabase",
]);

function reservado(apelido) {
  return RESERVADOS.has(apelido)
    || apelido.includes("unlibrary")
    || /^(admin|suporte)([._-]|[0-9])/.test(apelido)
    || /(^|[._-])(admin|suporte|oficial)([._-]|$)/.test(apelido);
}

// Limite simples por IP, na memória da função: conferir o @ digitando
// gasta poucas consultas; varredura em massa bate no teto rápido.
const JANELA_MS = 10 * 60 * 1000;
const TETO = 40;
const consultas = new Map();

function passouDoLimite(ip) {
  const agora = Date.now();
  const recentes = (consultas.get(ip) || []).filter((t) => agora - t < JANELA_MS);
  recentes.push(agora);
  consultas.set(ip, recentes);
  if (consultas.size > 5000) {
    for (const [chave, tempos] of consultas) {
      if (!tempos.some((t) => agora - t < JANELA_MS)) consultas.delete(chave);
    }
  }
  return recentes.length > TETO;
}

async function lerCorpo(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") {
    try { return JSON.parse(req.body); } catch { return {}; }
  }
  const partes = [];
  for await (const parte of req) partes.push(parte);
  try { return JSON.parse(Buffer.concat(partes).toString("utf8") || "{}"); }
  catch { return {}; }
}

// Logado conferindo na conta: exclui o próprio @ da consulta.
// Token inválido não vira erro, só conta como visita comum.
async function usuarioDoToken(req, servico) {
  const cabecalho = req.headers.authorization || "";
  if (!cabecalho.startsWith("Bearer ")) return null;
  try {
    const r = await fetch(SUPA_URL + "/auth/v1/user", {
      headers: { apikey: servico, Authorization: cabecalho },
      signal: AbortSignal.timeout(8000),
    });
    if (!r.ok) return null;
    const usuario = await r.json();
    return usuario && usuario.id ? usuario.id : null;
  } catch { return null; }
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST")
    return res.status(405).json({ erro: "metodo_nao_aceito", mensagem: "Este endereço não aceita esse tipo de pedido." });

  // Só o próprio site consulta: origem de fora nem chega no banco.
  const origem = req.headers.origin || "";
  if (origem) {
    let hospedeiro = "";
    try { hospedeiro = new URL(origem).host; } catch { /* origem torta cai fora */ }
    if (hospedeiro !== req.headers.host)
      return res.status(403).json({ erro: "origem_nao_aceita", mensagem: "Essa consulta só sai de dentro da UnLibrary." });
  }

  const ip = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim()
    || req.socket?.remoteAddress || "sem-ip";
  if (passouDoLimite(ip))
    return res.status(429).json({ erro: "muitas_consultas", mensagem: "Muitas consultas seguidas. Espera um pouco e tenta de novo." });

  const corpo = await lerCorpo(req);
  const apelido = String(corpo.apelido || "").trim().toLowerCase().replace(/^@+/, "");
  if (!/^[a-z0-9][a-z0-9_.-]{2,29}$/.test(apelido))
    return res.status(200).json({ disponivel: false, motivo: "formato" });
  if (reservado(apelido))
    return res.status(200).json({ disponivel: false, motivo: "reservado" });

  const servico = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!servico) return res.status(503).json({ erro: "indisponivel", mensagem: "Não consegui conferir esse @ agora. Tenta de novo daqui a pouco." });

  try {
    const excluir = await usuarioDoToken(req, servico);
    const r = await fetch(SUPA_URL + "/rest/v1/rpc/apelido_disponivel", {
      method: "POST",
      headers: {
        apikey: servico,
        Authorization: "Bearer " + servico,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ p_apelido: apelido, p_excluir: excluir }),
    });
    if (!r.ok) return res.status(503).json({ erro: "indisponivel", mensagem: "Não consegui conferir esse @ agora. Tenta de novo daqui a pouco." });
    const disponivel = (await r.json()) === true;
    return res.status(200).json({
      disponivel,
      motivo: disponivel ? "livre" : "ocupado",
    });
  } catch {
    return res.status(503).json({ erro: "indisponivel", mensagem: "Não consegui conferir esse @ agora. Tenta de novo daqui a pouco." });
  }
}
