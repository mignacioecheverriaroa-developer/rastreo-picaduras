"use strict";
// Página de pago SIMULADO (solo modo prueba). Lee el código del plan del teléfono: nunca viaja en la URL.
(function () {
  const $ = (s) => document.querySelector(s);
  let codigo = null;
  try { codigo = localStorage.getItem("rp_plan_v1"); } catch (_) { /* sin almacenamiento */ }

  function error(texto) {
    $("#pago-error").textContent = texto;
    $("#pago-error").hidden = false;
  }

  fetch("/api/catalogo").then((r) => r.json()).then((c) => {
    if (c.plan_ia && c.plan_ia.activo) {
      $("#pago-monto").firstChild.textContent = `$${Number(c.plan_ia.precio_clp).toLocaleString("es-CL")}`;
    }
  }).catch(() => { /* el precio es solo informativo */ });

  if (!codigo) {
    error("No encontré un plan en este teléfono. Vuelve a la app y toca «Suscribirme».");
    $("#pago-aprobar").disabled = true;
  }

  $("#pago-aprobar").addEventListener("click", async () => {
    $("#pago-aprobar").disabled = true;
    try {
      const r = await fetch("/api/pagos/simulado/confirmar", { method: "POST", headers: { "X-Suscripcion": codigo } });
      if (!r.ok) throw new Error();
      window.location.href = "/#plan";
    } catch (_) {
      $("#pago-aprobar").disabled = false;
      error("No se pudo confirmar el pago de prueba. Intenta de nuevo.");
    }
  });
})();
