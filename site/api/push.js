// api-push.js — funcao serverless Vercel (Node, ESM, sem dependencias) do Web Push.
// Colocar em site/api/push.js (ou equivalente) JUNTO do front que assina.
// POST autenticado (Bearer do Supabase Auth). Acoes no corpo JSON:
//   {acao:"assinar", assinatura:{endpoint, keys:{p256dh, auth}}}
//   {acao:"desassinar", endpoint}
//   {acao:"testar"}  -> push de teste so para os aparelhos do proprio usuario
// Envs: VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY, VAPID_SUBJECT.
// Assinaturas gravadas via REST com o JWT do usuario (RLS: so as proprias).
// Nunca loga chaves nem endpoints inteiros.
// --- Web Push com crypto nativo (VAPID ES256 + aes128gcm, RFC 8291/8188) ---
import crypto from "node:crypto";

const b64uParaBuf = (s) => Buffer.from(String(s).replace(/-/g, "+").replace(/_/g, "/"), "base64");
const bufParaB64u = (b) => Buffer.from(b).toString("base64url");

function hkdfExpand(prk, info, tamanho) {
  const blocos = [];
  let anterior = Buffer.alloc(0);
  let gerado = 0;
  for (let i = 1; gerado < tamanho; i++) {
    anterior = crypto.createHmac("sha256", prk)
      .update(Buffer.concat([anterior, info, Buffer.from([i])])).digest();
    blocos.push(anterior);
    gerado += anterior.length;
  }
  return Buffer.concat(blocos).subarray(0, tamanho);
}
const hkdfExtract = (salt, ikm) => crypto.createHmac("sha256", salt).update(ikm).digest();

// Criptografa o payload para uma assinatura {endpoint, keys:{p256dh, auth}}.
export function criptografarPush(assinatura, payloadTexto) {
  const uaPublica = b64uParaBuf(assinatura.keys.p256dh);   // 65 bytes, ponto nao comprimido
  const authSecret = b64uParaBuf(assinatura.keys.auth);    // 16 bytes
  if (uaPublica.length !== 65 || uaPublica[0] !== 4) throw new Error("p256dh invalido");
  if (authSecret.length < 16) throw new Error("auth invalido");

  const ecdh = crypto.createECDH("prime256v1");
  const asPublica = ecdh.generateKeys();                   // 65 bytes
  const segredo = ecdh.computeSecret(uaPublica);
  const salt = crypto.randomBytes(16);

  const prkChave = hkdfExtract(authSecret, segredo);
  const infoChave = Buffer.concat([
    Buffer.from("WebPush: info\0", "utf8"), uaPublica, asPublica,
  ]);
  const ikm = hkdfExpand(prkChave, infoChave, 32);
  const prk = hkdfExtract(salt, ikm);
  const cek = hkdfExpand(prk, Buffer.from("Content-Encoding: aes128gcm\0", "utf8"), 16);
  const nonce = hkdfExpand(prk, Buffer.from("Content-Encoding: nonce\0", "utf8"), 12);

  // Registro unico: payload + delimitador 0x02 (RFC 8188)
  const textoPuro = Buffer.concat([Buffer.from(payloadTexto, "utf8"), Buffer.from([2])]);
  const cipher = crypto.createCipheriv("aes-128-gcm", cek, nonce);
  const cifrado = Buffer.concat([cipher.update(textoPuro), cipher.final(), cipher.getAuthTag()]);

  const rs = Buffer.alloc(4); rs.writeUInt32BE(4096, 0);
  return Buffer.concat([salt, rs, Buffer.from([asPublica.length]), asPublica, cifrado]);
}

function jwtVapid(endpoint) {
  const pub = process.env.VAPID_PUBLIC_KEY;
  const priv = process.env.VAPID_PRIVATE_KEY;
  const sub = process.env.VAPID_SUBJECT || "mailto:envios.unlibrary@outlook.com";
  if (!pub || !priv) throw new Error("VAPID nao configurado");
  const pubBuf = b64uParaBuf(pub);
  if (pubBuf.length !== 65) throw new Error("VAPID_PUBLIC_KEY invalida");
  const chave = crypto.createPrivateKey({
    key: {
      kty: "EC", crv: "P-256",
      x: bufParaB64u(pubBuf.subarray(1, 33)),
      y: bufParaB64u(pubBuf.subarray(33, 65)),
      d: priv,
    },
    format: "jwk",
  });
  const cabecalho = bufParaB64u(JSON.stringify({ typ: "JWT", alg: "ES256" }));
  const corpo = bufParaB64u(JSON.stringify({
    aud: new URL(endpoint).origin,
    exp: Math.floor(Date.now() / 1000) + 12 * 3600,
    sub,
  }));
  const assinatura = crypto.sign("sha256", Buffer.from(`${cabecalho}.${corpo}`),
    { key: chave, dsaEncoding: "ieee-p1363" });
  return { jwt: `${cabecalho}.${corpo}.${bufParaB64u(assinatura)}`, pub };
}

// Envia uma notificacao para UMA assinatura. Retorna o status HTTP do push service.

// So servicos oficiais de push do navegador. Sem isso, uma assinatura
// gravada direto no banco fazia o servidor POSTar pra qualquer URL (SSRF).
function endpointPushValido(endpoint) {
  try {
    const u = new URL(String(endpoint || ""));
    if (u.protocol !== "https:") return false;
    const host = u.hostname.toLowerCase();
    return host === "fcm.googleapis.com"
      || host === "updates.push.services.mozilla.com"
      || host === "web.push.apple.com"
      || host.endsWith(".notify.windows.com")
      || host.endsWith(".wns.windows.com");
  } catch { return false; }
}

export async function enviarPushParaAssinatura(assinatura, { titulo, corpo, url } = {}) {
  if (!endpointPushValido(assinatura && assinatura.endpoint)) return 400;
  const payload = JSON.stringify({ titulo: titulo || "UnLibrary", corpo: corpo || "", url: url || "/" });
  const corpoCifrado = criptografarPush(assinatura, payload);
  const { jwt, pub } = jwtVapid(assinatura.endpoint);
  const resp = await fetch(assinatura.endpoint, {
    method: "POST",
    headers: {
      "Authorization": `vapid t=${jwt}, k=${pub}`,
      "Content-Encoding": "aes128gcm",
      "Content-Type": "application/octet-stream",
      "TTL": "86400",
      "Urgency": "normal",
    },
    body: corpoCifrado,
  });
  return resp.status; // 201 ok; 404/410 = assinatura morta
}

const SUPA_URL = process.env.SUPABASE_URL || "https://ysfpkfqoxuzykftohzpg.supabase.co";
const SUPA_ANON = "sb_publishable_dX50EJ1g8dDOIUnXpt5ZMQ_GOrvXbIQ"; // chave publishable publica, a mesma do front

async function lerCorpo(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") { try { return JSON.parse(req.body); } catch { return {}; } }
  const partes = [];
  for await (const parte of req) partes.push(parte);
  try { return JSON.parse(Buffer.concat(partes).toString("utf8") || "{}"); } catch { return {}; }
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "Este endereço não aceita esse tipo de pedido." });
  const token = String(req.headers.authorization || "").replace(/^Bearer\s+/i, "");
  if (!token) return res.status(401).json({ erro: "Entre na sua conta pra mexer nos avisos." });

  // Valida o JWT no Supabase Auth e descobre quem e o usuario.
  const respUser = await fetch(`${SUPA_URL}/auth/v1/user`, {
    headers: { apikey: SUPA_ANON, Authorization: `Bearer ${token}` },
  });
  if (!respUser.ok) return res.status(401).json({ erro: "Sua sessão venceu. Entra de novo pra mexer nos avisos." });
  const usuario = await respUser.json();
  if (!usuario?.id) return res.status(401).json({ erro: "Sua sessão venceu. Entra de novo pra mexer nos avisos." });

  const cabecalhos = {
    apikey: SUPA_ANON,
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
  };
  const corpoReq = await lerCorpo(req);
  const acao = corpoReq?.acao;

  try {
    if (acao === "assinar") {
      const a = corpoReq.assinatura || {};
      const endpoint = String(a.endpoint || "");
      const p256dh = String(a.keys?.p256dh || "");
      const auth = String(a.keys?.auth || "");
      const urlOk = endpointPushValido(endpoint);
      if (!urlOk || b64uParaBuf(p256dh).length !== 65 || b64uParaBuf(auth).length < 16)
        return res.status(400).json({ erro: "Não consegui registrar este aparelho pros avisos. Tenta de novo." });
      const resp = await fetch(`${SUPA_URL}/rest/v1/push_assinaturas?on_conflict=endpoint`, {
        method: "POST",
        headers: { ...cabecalhos, Prefer: "resolution=merge-duplicates,return=minimal" },
        body: JSON.stringify({
          user_id: usuario.id, endpoint, p256dh, auth,
          user_agent: String(req.headers["user-agent"] || "").slice(0, 300),
          atualizado_em: new Date().toISOString(),
        }),
      });
      if (!resp.ok) return res.status(502).json({ erro: "Não consegui ligar os avisos neste aparelho agora. Tenta de novo daqui a pouco." });
      return res.status(200).json({ ok: true });
    }

    if (acao === "desassinar") {
      const endpoint = String(corpoReq.endpoint || "");
      if (!endpoint) return res.status(400).json({ erro: "Não consegui identificar este aparelho pros avisos." });
      const resp = await fetch(
        `${SUPA_URL}/rest/v1/push_assinaturas?endpoint=eq.${encodeURIComponent(endpoint)}`,
        { method: "DELETE", headers: cabecalhos });
      if (!resp.ok) return res.status(502).json({ erro: "Não consegui desligar os avisos neste aparelho agora. Tenta de novo daqui a pouco." });
      return res.status(200).json({ ok: true });
    }

    if (acao === "testar") {
      const resp = await fetch(
        `${SUPA_URL}/rest/v1/push_assinaturas?user_id=eq.${usuario.id}&select=id,endpoint,p256dh,auth`,
        { headers: cabecalhos });
      if (!resp.ok) return res.status(502).json({ erro: "Não consegui ler seus aparelhos de aviso agora." });
      const linhas = await resp.json();
      let enviados = 0, removidos = 0, falhas = 0;
      for (const linha of linhas) {
        try {
          const status = await enviarPushParaAssinatura(
            { endpoint: linha.endpoint, keys: { p256dh: linha.p256dh, auth: linha.auth } },
            { titulo: "UnLibrary", corpo: "Notificações ativadas. Você será avisado quando entrar livro novo.", url: "/" });
          if (status === 404 || status === 410) {
            await fetch(`${SUPA_URL}/rest/v1/push_assinaturas?id=eq.${linha.id}`,
              { method: "DELETE", headers: cabecalhos });
            removidos++;
          } else if (status >= 200 && status < 300) enviados++;
          else falhas++;
        } catch { falhas++; }
      }
      return res.status(200).json({ ok: true, total: linhas.length, enviados, removidos, falhas });
    }

    return res.status(400).json({ erro: "Não reconheci esse pedido. Atualiza a página e tenta de novo." });
  } catch {
    return res.status(500).json({ erro: "Não deu pra concluir agora. Tenta de novo daqui a pouco." });
  }
}
