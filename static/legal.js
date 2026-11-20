"use strict";
/* Completa las páginas legales con los datos del responsable configurados en el servidor (una sola fuente). */
(async () => {
  try {
    const resp = await fetch("/api/legal");
    if (!resp.ok) return;
    const datos = await resp.json();
    document.querySelectorAll("[data-legal]").forEach((n) => {
      const valor = n.dataset.legal.split(".").reduce((o, k) => (o == null ? o : o[k]), datos);
      if (valor != null) n.textContent = String(valor);
    });
  } catch (_) { /* sin conexión: quedan los textos por defecto */ }
})();
