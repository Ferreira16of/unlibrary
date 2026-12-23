// _push.js — modulo reutilizavel (copia de /tmp/unlib-push/enviar-push.js) de Web Push do UnLibrary (sem dependencias).
// Uso (server-side): import { enviarPushParaUsuario } from "./_push.js";
// Requer envs: VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY, VAPID_SUBJECT e
// SUPABASE_SERVICE_ROLE_KEY (para ler/apagar assinaturas de OUTROS usuarios;
// sem ela, enviarPushParaUsuario lanca erro claro e nada e enviado).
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

// Envia para todos os aparelhos de um usuario. Remove assinaturas mortas (404/410).
export async function enviarPushParaUsuario(userId, { titulo, corpo, url } = {}) {
  const serviceRole = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!serviceRole) {
    const erro = new Error("SUPABASE_SERVICE_ROLE_KEY ausente no servidor: envio para outros usuarios indisponivel");
    erro.codigo = "sem-service-role";
    throw erro;
  }
  const cabecalhos = { apikey: serviceRole, Authorization: `Bearer ${serviceRole}` };
  const resp = await fetch(
    `${SUPA_URL}/rest/v1/push_assinaturas?user_id=eq.${encodeURIComponent(userId)}&select=id,endpoint,p256dh,auth`,
    { headers: cabecalhos });
  if (!resp.ok) throw new Error(`leitura de assinaturas falhou (${resp.status})`);
  const linhas = await resp.json();
  let enviados = 0, removidos = 0, falhas = 0;
  for (const linha of linhas) {
    try {
      const status = await enviarPushParaAssinatura(
        { endpoint: linha.endpoint, keys: { p256dh: linha.p256dh, auth: linha.auth } },
        { titulo, corpo, url });
      if (status === 404 || status === 410) {
        await fetch(`${SUPA_URL}/rest/v1/push_assinaturas?id=eq.${linha.id}`,
          { method: "DELETE", headers: cabecalhos });
        removidos++;
      } else if (status >= 200 && status < 300) enviados++;
      else falhas++;
    } catch { falhas++; }
  }
  return { total: linhas.length, enviados, removidos, falhas };
}
