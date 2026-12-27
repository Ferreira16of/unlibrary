// Modelo visual dos emails da UnLibrary: mesma identidade do site
// (fundo escuro, dourado, favicon da casa, serifada editorial), em HTML de
// email com estilos inline. Usado pelo hook de conta e pelo envio de livro.
export function escaparHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function modeloEmail({ sobrelinha, titulo, tituloDestaque, corpo, botao, link, nota, preheader }) {
  const tituloHtml = tituloDestaque
    ? `${escaparHtml(titulo)} <em style="color:#d9a441;font-style:italic">${escaparHtml(tituloDestaque)}</em>`
    : escaparHtml(titulo);
  const acao = botao && link
    ? `<tr><td align="center" style="padding:30px 0 8px">
         <a href="${escaparHtml(link)}" style="display:inline-block;background:#d9a441;color:#171408;text-decoration:none;font-family:Arial,Helvetica,sans-serif;font-weight:bold;font-size:16px;padding:16px 34px;border-radius:999px">${escaparHtml(botao)}</a>
       </td></tr>
       <tr><td align="center" style="padding:14px 8px 0;font-family:Arial,Helvetica,sans-serif;font-size:12.5px;line-height:1.6;color:#8d8570">
         Se o botão não abrir, copie este endereço no navegador:<br>
         <a href="${escaparHtml(link)}" style="color:#d9a441;word-break:break-all">${escaparHtml(link)}</a>
       </td></tr>`
    : "";
  // Preheader: a linha que a caixa de entrada mostra ao lado do
  // assunto. Sem ele, o cliente de email pesca o texto que achar
  // (inclusive o endereco cru do botao) e o email parece spam.
  const previa = escaparHtml(preheader ||
    (titulo + " " + (tituloDestaque || "")).trim() + " — UnLibrary, clássicos na grafia de hoje.");
  return `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><meta name="supported-color-schemes" content="dark"><title>${escaparHtml(titulo)} ${escaparHtml(tituloDestaque || "")} · UnLibrary</title></head><body style="margin:0;padding:0;background:#0f110e">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all">${previa}&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0f110e;padding:36px 16px">
<tr><td align="center">
<table role="presentation" width="560" cellpadding="0" cellspacing="0" style="max-width:560px;width:100%;background:#191c17;border:1px solid #33362c;border-radius:20px">
<tr><td style="padding:14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid rgba(217,164,65,.35);border-radius:14px">
<tr><td align="center" style="padding:38px 36px 34px">
  <img src="https://unlib.vercel.app/icon-192-v2.png" alt="UnLibrary" width="72" height="72" style="display:block;width:72px;height:72px;border-radius:18px;margin:0 auto 18px">
  <p style="margin:0 0 10px;font-family:'Courier New',monospace;font-size:11px;letter-spacing:3px;color:#d9a441;text-transform:uppercase">${escaparHtml(sobrelinha)}</p>
  <h1 style="margin:0 0 16px;font-family:Georgia,'Times New Roman',serif;font-weight:bold;font-size:33px;line-height:1.12;color:#ece5d3">${tituloHtml}</h1>
  <p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.65;color:#b3ab94">${corpo}</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">${acao}</table>
  <p style="margin:28px 0 0;padding-top:20px;border-top:1px solid #33362c;font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.6;color:#8d8570">${nota || "Se não foi você que pediu, ignore este email. Nada muda na sua conta."}</p>
</td></tr></table></td></tr>
</table>
<p style="margin:20px 0 0;font-family:Fraunces,Georgia,'Times New Roman',serif;font-size:15px;color:#8d8570"><em style="color:#d9a441">Un</em><strong style="color:#ece5d3">Library</strong> · clássicos na grafia de hoje</p>
</td></tr></table></body></html>`;
}
