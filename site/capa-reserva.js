/* UnLibrary — capa externa que falha cai pra capa da casa.
   Sem handler inline: o CSP usa script-src-attr 'none'. */
document.addEventListener("error", function (evento) {
  var img = evento.target;
  if (!img || img.tagName !== "IMG") return;
  if (img.dataset.removeSeErro) { img.remove(); return; }
  var reserva = img.dataset.capaReserva;
  if (reserva && img.src.indexOf(reserva) === -1) {
    img.removeAttribute("data-capa-reserva");
    img.removeAttribute("srcset");
    img.src = reserva;
  }
}, true);
