// Modelo visual dos emails da UnLibrary: mesma identidade do site
// (fundo escuro, dourado, selo "Un", serifada editorial), em HTML de
// email com estilos inline. Usado pelo hook de conta e pelo envio de livro.
export function escaparHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function modeloEmail({ sobrelinha, titulo, tituloDestaque, corpo, botao, link, nota }) {
  const tituloHtml = tituloDestaque
    ? `${escaparHtml(titulo)} <em style="color:#d9a441;font-style:italic">${escaparHtml(tituloDestaque)}</em>`
    : escaparHtml(titulo);
  const acao = botao && link
    ? `<tr><td align="center" style="padding:30px 0 8px">
         <a href="${escaparHtml(link)}" style="display:inline-block;background:#d9a441;color:#171408;text-decoration:none;font-family:Arial,Helvetica,sans-serif;font-weight:bold;font-size:16px;padding:16px 34px;border-radius:999px">${escaparHtml(botao)}</a>
       </td></tr>
       <tr><td align="center" style="padding:14px 8px 0;font-family:Arial,Helvetica,sans-serif;font-size:12.5px;line-height:1.6;color:#8d8570">
         Se o botão não abrir, copia este endereço no navegador:<br>
         <a href="${escaparHtml(link)}" style="color:#d9a441;word-break:break-all">${escaparHtml(link)}</a>
       </td></tr>`
    : "";
  return `<!doctype html><html lang="pt-BR"><body style="margin:0;padding:0;background:#0f110e">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0f110e;padding:36px 16px">
<tr><td align="center">
<table role="presentation" width="560" cellpadding="0" cellspacing="0" style="max-width:560px;width:100%;background:#191c17;border:1px solid #33362c;border-radius:20px">
<tr><td style="padding:14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid rgba(217,164,65,.35);border-radius:14px">
<tr><td align="center" style="padding:38px 36px 34px">
  <div style="width:64px;height:64px;line-height:64px;border-radius:50%;background:#d9a441;color:#171408;font-family:Georgia,'Times New Roman',serif;font-style:italic;font-weight:bold;font-size:24px;text-align:center;margin:0 auto 18px">Un</div>
  <p style="margin:0 0 10px;font-family:'Courier New',monospace;font-size:11px;letter-spacing:3px;color:#d9a441;text-transform:uppercase">${escaparHtml(sobrelinha)}</p>
  <h1 style="margin:0 0 16px;font-family:Georgia,'Times New Roman',serif;font-weight:bold;font-size:33px;line-height:1.12;color:#ece5d3">${tituloHtml}</h1>
  <p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.65;color:#b3ab94">${corpo}</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">${acao}</table>
  <p style="margin:28px 0 0;padding-top:20px;border-top:1px solid #33362c;font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.6;color:#8d8570">${nota || "Se não foi você que pediu, ignora este email. Nada muda na sua conta."}</p>
</td></tr></table></td></tr>
</table>
<p style="margin:20px 0 0;font-family:Georgia,'Times New Roman',serif;font-style:italic;font-size:14px;color:#8d8570">UnLibrary · clássicos em português de hoje</p>
</td></tr></table></body></html>`;
}
