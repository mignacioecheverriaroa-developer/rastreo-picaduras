"use strict";
/* Rastreo de Picaduras: interfaz. Sin frameworks. Todo texto de usuario o del servidor se inserta con
   textContent; solo los dibujos de avatares.js (constantes propias) se insertan como SVG. */

const A = AVATARES;
const CLAVE_GUIA = "rp_guia_v1";
const CLAVE_CASO = "rp_caso_v1"; // solo si el usuario lo pide: acceso al caso para el seguimiento (72 h)
const CLAVE_PLAN = "rp_plan_v1"; // código anónimo del Plan con IA (no es un dato de salud)

const PRESETS = {
  pita: { nombre: "Pita", rol: "Exploradora curiosa", grupo: "personas" },
  ana: { nombre: "Dra. Ana", rol: "Calma y precisa", grupo: "personas" },
  toby: { nombre: "Toby", rol: "Perro leal y atento", grupo: "animales" },
  michi: { nombre: "Michi", rol: "Gata observadora", grupo: "animales" },
  chinita: { nombre: "Chinita", rol: "Alegre y bien chilena", grupo: "mascota" },
};
const GRUPOS = [
  ["personas", "Personas", ""],
  ["animales", "Los animales más queridos", "Perros y gatos son las mascotas más comunes del mundo."],
  ["mascota", "Mascota de la app", ""],
];

// [id del catálogo, dibujo, nombre, etiqueta, peligroso]
const BICHOS_GRILLA = [
  ["arana_rincon", "arana", "Araña de rincón", "Peligrosa", true],
  ["arana_trigo", "arana_trigo", "Araña del trigo", "Peligrosa", true],
  ["mosquito", "zancudo", "Zancudo", "Común", false],
  ["abeja", "abeja", "Abeja", "Alergia", false],
  ["avispa", "avispa", "Avispa", "Alergia", false],
  ["mordedura_perro", "perro", "Perro", "Mordedura", false],
  ["mordedura_gato", "gato", "Gato", "Mordedura", false],
  ["mordedura_murcielago", "murcielago", "Murciélago", "Rabia", true],
];
const CAUSA_A_BICHO = {
  arana_rincon: "arana", arana_trigo: "arana_trigo", mosquito: "zancudo", mosquito_aedes: "zancudo",
  abeja: "abeja", avispa: "avispa", mordedura_perro: "perro", mordedura_gato: "gato", mordedura_murcielago: "murcielago",
};
const ALARMA = ["dificultad_respirar", "hinchazon_cara", "desmayo_confusion", "orina_oscura", "piel_amarilla",
  "calambres_rigidez", "sudoracion_palpitaciones", "vomitos", "fiebre", "ronchas_lejos", "sangrado"];
const EMERGENCIA_INMEDIATA = ["dificultad_respirar", "hinchazon_cara", "desmayo_confusion"];
const CORTOS = {
  mancha_violacea: "Se puso morada o negra", halo_palido: "Zona pálida alrededor", ampolla: "Ampolla",
  lesion_crece: "Está creciendo", ardor_quemazon: "Arde o quema", calor_pus: "Calor o pus", picazon_local: "Pica",
  varios_puntos: "Varios puntitos", herida_abierta: "Herida o marcas de dientes", golpe_previo: "Hubo un golpe antes",
  dificultad_respirar: "Me cuesta respirar", hinchazon_cara: "Se hinchan cara o labios",
  desmayo_confusion: "Mareo fuerte o desmayo", orina_oscura: "Orina oscura", piel_amarilla: "Piel u ojos amarillos",
  calambres_rigidez: "Calambres que se extienden", sudoracion_palpitaciones: "Sudor o palpitaciones",
  vomitos: "Náuseas o vómitos", fiebre: "Fiebre", ronchas_lejos: "Ronchas en otras partes",
  sangrado: "Sangrado o moretones sin golpe",
};
const SIGNOS = {
  placa_livedoide: "Manchas pálidas y violáceas mezcladas",
  halo_palido_isquemico: "Halo pálido o blanquecino",
  centro_violaceo_o_necrotico: "Centro violáceo, gris o negro",
  ampolla_o_vesicula: "Ampolla o vesícula",
  bordes_irregulares_con_eritema: "Bordes irregulares y enrojecidos",
  edema_marcado: "Hinchazón marcada",
  punto_de_inoculacion: "Punto de picadura visible",
};
const ESTADO_SIGNO = { presente: "Presente", ausente: "No se ve", no_evaluable: "No evaluable" };
const PROB = { alta: ["3", "Coincidencia alta"], media: ["2", "Coincidencia media"], baja: ["1", "Coincidencia baja"] };
const MENSAJES = {
  emergencia: "Esto puede ser serio. Llama al 131 ahora; si estás con alguien, pídele ayuda. Yo me quedo aquí.",
  urgencia: "Vi señales que es mejor que revise un médico hoy. No es un diagnóstico, pero es mejor no esperar. Te dejo lo que puedes hacer mientras llegas.",
  consulta_24h: "Conviene que un médico te vea dentro de las próximas 24 horas. Mientras, vigila si la lesión cambia.",
  consulta_medica: "No vi señales de alarma, pero igual confírmalo con un médico. Si algo cambia, vuelve a revisarlo.",
};
const TEXTOS_ANALIZANDO = ["Busco las señales de la araña de rincón.", "Reviso el color, los bordes y el centro de la lesión.",
  "Comparo la foto con lo que me contaste.", "Esto puede tardar hasta un minuto."];

const TEXTOS_IDENTIFICANDO = ["Miro la forma del cuerpo y de las patas.", "Busco la mancha de violín de la araña de rincón.",
  "Comparo con las especies de Chile.", "Esto puede tardar hasta un minuto."];
const MAX_MB_FOTO = 10;

const estado = {
  catalogo: null, especies: null, espHistorial: [], espActual: null, identFotoUrl: null, guia: cargarGuia(), seleccion: null, borrador: null, volverA: null,
  consentido: false, ia: false, fotos: [], caso: null, resp: null,
  seg: null, seguimientosHechos: 0, maxSeguimientos: 2,
};

/* ---------------- Utilidades ---------------- */

const $ = (sel) => document.querySelector(sel);

function el(tag, props = {}, ...hijos) {
  const nodo = Object.assign(document.createElement(tag), props);
  nodo.append(...hijos.filter((h) => h !== null && h !== undefined && h !== false));
  return nodo;
}

function dibujo(markup, etiqueta) {
  const t = document.createElement("template");
  t.innerHTML = markup.trim(); // solo constantes de avatares.js
  const svg = t.content.firstElementChild;
  if (etiqueta) { svg.setAttribute("role", "img"); svg.setAttribute("aria-label", etiqueta); }
  else { svg.removeAttribute("role"); svg.removeAttribute("aria-label"); svg.setAttribute("aria-hidden", "true"); }
  return svg;
}

const icono = (nombre) => dibujo(A.ICONOS[nombre]);

function pintarIconos(raiz = document) {
  raiz.querySelectorAll("[data-icono]").forEach((n) => { if (!n.firstChild || n.dataset.iconoListo !== "1") {
    n.prepend(icono(n.dataset.icono)); n.dataset.iconoListo = "1"; } });
}

function caja(clase, nodo) {
  return el("span", { className: `av-caja ${clase}` }, nodo);
}

function error(id, msg) {
  const n = $(id);
  n.textContent = msg || "";
  n.hidden = !msg;
}

async function api(url, { sinCaso = false, ...opciones } = {}) {
  const headers = { ...(opciones.headers || {}) };
  if (estado.caso && !sinCaso) headers["X-Caso-Token"] = estado.caso.token;
  const plan = leerPlan();
  if (plan) headers["X-Suscripcion"] = plan;
  let resp;
  try {
    resp = await fetch(url, { ...opciones, headers });
  } catch (_) {
    throw new Error("No hay conexión. Revisa tu internet. Si es urgente, llama al 131.");
  }
  if (!resp.ok) {
    let detalle = "Ocurrió un problema. Intenta nuevamente.";
    try { const d = await resp.json(); if (typeof d.detail === "string") detalle = d.detail; } catch (_) { /* sin JSON */ }
    const e = new Error(detalle);
    e.status = resp.status;
    throw e;
  }
  return resp.status === 204 ? null : resp.json();
}

function mostrar(id) {
  document.querySelectorAll(".pantalla").forEach((p) => { p.hidden = p.id !== id; });
  $("#barra").hidden = id === "p-guia" || id === "p-avatar" || !estado.guia;
  window.scrollTo({ top: 0 });
  const titulo = $(`#${id} h1`);
  if (titulo) { titulo.tabIndex = -1; titulo.focus({ preventScroll: true }); }
}

/* ---------------- Guía (guardado solo en este dispositivo) ---------------- */

function nombreLimpio(n) {
  const t = typeof n === "string" ? n.replace(/\s+/g, " ").trim().slice(0, 14) : "";
  return t || "Cami";
}

function cargarGuia() {
  try {
    const g = JSON.parse(localStorage.getItem(CLAVE_GUIA) || "null");
    if (!g || typeof g !== "object") return null;
    if (g.tipo === "humano") return { tipo: "humano", humano: A.validarHumano(g.humano), nombre: nombreLimpio(g.nombre) };
    if (PRESETS[g.tipo]) return { tipo: g.tipo, humano: A.validarHumano(g.humano), nombre: nombreLimpio(g.nombre) };
  } catch (_) { /* almacenamiento no disponible */ }
  return null;
}

function guardarGuia() {
  try { localStorage.setItem(CLAVE_GUIA, JSON.stringify(estado.guia)); } catch (_) { /* modo privado: solo en memoria */ }
}

function infoGuia(g = estado.guia) {
  if (!g) return { nombre: "tu guía", svg: () => A.humano(A.HUMANO_DEFECTO, "feliz") };
  if (g.tipo === "humano") return { nombre: g.nombre, svg: (m) => A.humano(g.humano, m) };
  return { nombre: PRESETS[g.tipo].nombre, svg: (m) => A.GUIAS[g.tipo][m] };
}

function pintarGuia() {
  const info = infoGuia();
  document.querySelectorAll("[data-guia-avatar]").forEach((n) => n.replaceChildren(dibujo(info.svg("feliz"), `${info.nombre}, tu guía`)));
  document.querySelectorAll("[data-guia-nombre]").forEach((n) => { n.textContent = info.nombre; });
}

/* ---------------- Pantalla: elegir guía ---------------- */

function construirGuias() {
  const cont = $("#grupos-guias");
  cont.replaceChildren(...GRUPOS.map(([grupo, titulo, sub]) => {
    const cartas = Object.entries(PRESETS).filter(([, p]) => p.grupo === grupo).map(([id, p]) => {
      const b = el("button", { type: "button", className: "guia-carta" },
        el("span", { className: "marca-sel" }, icono("check")),
        caja("av-caja--md", dibujo(A.GUIAS[id].feliz, p.nombre)),
        el("span", { className: "guia-carta__nombre", textContent: p.nombre }),
        el("span", { className: "guia-carta__rol", textContent: p.rol }));
      b.dataset.guia = id;
      b.addEventListener("click", () => seleccionarGuia(id));
      return b;
    });
    return el("div", { className: "grupo-guias" },
      el("h2", { className: "subtitulo", textContent: titulo }),
      sub ? el("p", { className: "grupo-guias__sub", textContent: sub }) : null,
      el("div", { className: "grilla-guias" }, ...cartas));
  }));
}

function pintarTarjetaPropia() {
  const g = estado.guia;
  const cfg = g ? g.humano : A.HUMANO_DEFECTO;
  const nombre = g && g.tipo === "humano" ? g.nombre : (g && g.nombre) || "Cami";
  $("#propia-avatar").replaceChildren(dibujo(A.humano(cfg, "feliz"), "Tu avatar"));
  $("#propia-nombre").textContent = nombre;
}

function seleccionarGuia(id) {
  estado.seleccion = id;
  document.querySelectorAll(".guia-carta").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.guia === id)));
  const propia = id === "humano";
  $("#tarjeta-propia").classList.toggle("is-sel", propia);
  $("#btn-elegir-propia").setAttribute("aria-pressed", String(propia));
  $("#btn-elegir-propia").textContent = propia ? "Elegido" : "Elegir";
  const nombre = propia ? $("#propia-nombre").textContent : PRESETS[id].nombre;
  $("#txt-seguir-guia").textContent = `Seguir con ${nombre}`;
}

function abrirSelectorGuia(volverA) {
  estado.volverA = volverA || null;
  pintarTarjetaPropia();
  seleccionarGuia(estado.guia ? estado.guia.tipo : "humano");
  mostrar("p-guia");
}

$("#btn-elegir-propia").addEventListener("click", () => seleccionarGuia("humano"));
$("#btn-editar-avatar").addEventListener("click", abrirEditor);
$("#btn-cambiar-guia").addEventListener("click", () => {
  const visible = [...document.querySelectorAll(".pantalla")].find((p) => !p.hidden);
  abrirSelectorGuia(visible && visible.id !== "p-analizando" ? visible.id : "p-inicio");
});
$("#btn-seguir-guia").addEventListener("click", () => {
  const previo = estado.guia || { humano: A.HUMANO_DEFECTO, nombre: "Cami" };
  estado.guia = { tipo: estado.seleccion, humano: A.validarHumano(previo.humano),
    nombre: nombreLimpio(estado.seleccion === "humano" ? $("#propia-nombre").textContent : previo.nombre) };
  guardarGuia();
  pintarGuia();
  mostrar(estado.volverA || "p-inicio");
});

/* ---------------- Pantalla: crear avatar ---------------- */

function abrirEditor() {
  const g = estado.guia;
  estado.borrador = { ...(g ? g.humano : A.HUMANO_DEFECTO), nombre: $("#propia-nombre").textContent || "Cami" };
  $("#avatar-nombre").value = estado.borrador.nombre;
  pintarEditor();
  mostrar("p-avatar");
}

function construirEditor() {
  document.querySelectorAll("#p-avatar [data-opcion]").forEach((cont) => {
    const campo = cont.dataset.opcion;
    const esMuestra = cont.classList.contains("muestras");
    cont.replaceChildren(...A.OPCIONES[campo].map(([valor, etiqueta]) => {
      const b = esMuestra
        ? el("button", { type: "button", className: "muestra", ariaLabel: etiqueta, title: etiqueta })
        : el("button", { type: "button", className: "chip" }, icono("check"), el("span", { textContent: etiqueta }));
      if (esMuestra) b.style.background = valor;
      b.dataset.valor = valor;
      b.addEventListener("click", () => { estado.borrador[campo] = valor; pintarEditor(); });
      return b;
    }));
  });
}

function pintarEditor() {
  const b = estado.borrador;
  $("#avatar-preview").replaceChildren(dibujo(A.humano(b, "feliz"), "Vista previa de tu avatar"));
  $("#avatar-nombre-vista").textContent = nombreLimpio(b.nombre);
  document.querySelectorAll("#p-avatar [data-opcion]").forEach((cont) => {
    cont.querySelectorAll("button").forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.valor === b[cont.dataset.opcion])));
  });
}

$("#avatar-nombre").addEventListener("input", (e) => { estado.borrador.nombre = e.target.value; pintarEditor(); });
$("#btn-azar").addEventListener("click", () => {
  const uno = (lista) => lista[Math.floor(Math.random() * lista.length)][0];
  Object.keys(A.OPCIONES).forEach((campo) => { estado.borrador[campo] = uno(A.OPCIONES[campo]); });
  pintarEditor();
});
$("#btn-avatar-volver").addEventListener("click", () => mostrar("p-guia"));
$("#btn-avatar-listo").addEventListener("click", () => {
  const { nombre, ...cfg } = estado.borrador;
  estado.guia = { tipo: "humano", humano: A.validarHumano(cfg), nombre: nombreLimpio(nombre) };
  guardarGuia();
  pintarGuia();
  mostrar(estado.volverA || "p-inicio");
});

/* ---------------- Pantalla: inicio (permiso + fotos) ---------------- */

$("#form-consentimiento").addEventListener("change", (e) => {
  estado.consentido = [...e.currentTarget.querySelectorAll("[data-obligatorio]")].every((c) => c.checked);
  estado.ia = $("#consentimiento-ia").checked;
  if (!estado.ia && estado.fotos.length) { // sin permiso para la IA no se envían fotos: se descartan
    estado.fotos.forEach((f) => URL.revokeObjectURL(f.url));
    estado.fotos = [];
    pintarMiniaturas();
  }
  actualizarBotonesFoto();
});

function actualizarBotonesFoto() {
  const max = estado.catalogo?.max_fotos ?? 3;
  const sinIA = estado.consentido && !estado.ia;
  const habilitar = estado.consentido && estado.ia && estado.fotos.length < max;
  [["#lbl-camara", "#input-camara"], ["#lbl-galeria", "#input-galeria"]].forEach(([l, i]) => {
    $(l).classList.toggle("is-disabled", !habilitar);
    $(l).hidden = sinIA;
    $(i).disabled = !habilitar;
  });
  $("#b-consejos-foto").hidden = sinIA;
  $("#btn-sin-fotos").hidden = !sinIA;
  $("#aviso-permiso").hidden = estado.consentido;
  const n = estado.fotos.length;
  $("#btn-subir").hidden = !(estado.consentido && estado.ia && n);
  $("#txt-subir").textContent = `Continuar con ${n} ${n === 1 ? "foto" : "fotos"}`;
  // con fotos ya elegidas, el paso principal es continuar: la cámara pasa a botón secundario
  $("#lbl-camara").classList.toggle("btn--primario", n === 0);
  $("#lbl-camara").classList.toggle("btn--borde", n > 0);
}

function agregarFotos(lista) {
  const max = estado.catalogo?.max_fotos ?? 3;
  error("#error-foto");
  for (const f of lista) {
    if (estado.fotos.length >= max) { error("#error-foto", `Puedes subir hasta ${max} fotos.`); break; }
    if (!f.type.startsWith("image/")) { error("#error-foto", "Solo se aceptan imágenes."); continue; }
    estado.fotos.push({ archivo: f, url: URL.createObjectURL(f) });
  }
  pintarMiniaturas();
}

function pintarMiniaturas() {
  $("#miniaturas").replaceChildren(...estado.fotos.map((f, i) => {
    const quitar = el("button", { type: "button", ariaLabel: `Quitar foto ${i + 1}` }, icono("x"));
    quitar.addEventListener("click", () => {
      URL.revokeObjectURL(f.url);
      estado.fotos.splice(i, 1);
      error("#error-foto");
      pintarMiniaturas();
    });
    return el("li", {}, el("img", { src: f.url, alt: `Foto ${i + 1} de la lesión` }), quitar);
  }));
  actualizarBotonesFoto();
}

["#input-camara", "#input-galeria"].forEach((id) => $(id).addEventListener("change", (e) => {
  agregarFotos(e.target.files);
  e.target.value = "";
}));

$("#btn-subir").addEventListener("click", async (e) => {
  const boton = e.currentTarget;
  boton.disabled = true;
  error("#error-foto");
  try {
    await crearCaso();
  } catch (err) {
    error("#error-foto", err.message);
  } finally {
    boton.disabled = false;
  }
});

async function crearCaso() {
  if (estado.caso) { // volvió atrás: se borra el caso anterior antes de crear otro
    await api(`/api/casos/${estado.caso.id}`, { method: "DELETE" }).catch(() => {});
    estado.caso = null;
  }
  const datos = new FormData();
  if (estado.ia) estado.fotos.forEach((f) => datos.append("fotos", f.archivo));
  datos.append("consentimiento", "true");
  datos.append("consentimiento_ia", String(estado.ia));
  estado.caso = await api("/api/casos", { method: "POST", body: datos });
  const conFotos = estado.ia && estado.fotos.length > 0;
  $("#fotos-enviadas").hidden = !conFotos;
  $("#fotos-enviadas").replaceChildren(...(conFotos ? estado.fotos : []).map((f, i) => el("img", { src: f.url, alt: `Foto enviada ${i + 1}` })));
  const pie = $("#pie-fotos");
  pie.replaceChildren(icono("check"), el("span", { textContent: conFotos
    ? "Fotos enviadas · sin ubicación ni metadatos" : "Sin fotos: te orientaré solo con tus respuestas" }));
  $("#btn-cambiar-fotos").textContent = conFotos ? "Cambiar fotos" : "Volver al inicio";
  mostrar("p-sintomas");
}

$("#btn-sin-fotos").addEventListener("click", async (e) => {
  const boton = e.currentTarget;
  boton.disabled = true;
  error("#error-foto");
  try { await crearCaso(); } catch (err) { error("#error-foto", err.message); } finally { boton.disabled = false; }
});

/* ---------------- Pantalla: síntomas ---------------- */

function respuestasVacias() {
  return { tiempo_desde: null, zona: null, cantidad: "una", dolor: "ninguno", edad: null, animal_visto: "no_vio",
    local: new Set(), general: new Set(), dolor_aumenta: false, embarazo: false };
}

function chipBoton(texto, alarma = false) {
  return el("button", { type: "button", className: alarma ? "chip chip--alarma" : "chip" },
    icono("check"), el("span", { textContent: texto }));
}

function construirSintomas() {
  const c = estado.catalogo;
  estado.resp = respuestasVacias();

  // ¿Qué te picó?
  const cartas = BICHOS_GRILLA.map(([id, dib, nombre, tag, peligro]) => {
    const b = el("button", { type: "button", className: "bicho-carta" },
      caja("", dibujo(A.BICHOS[dib], nombre)),
      el("span", { className: "bicho-carta__nombre", textContent: nombre }),
      el("span", { className: peligro ? "tag tag--peligro" : "tag", textContent: tag }));
    b.dataset.animal = id;
    return b;
  });
  const noLoVi = el("button", { type: "button", className: "bicho-carta bicho-carta--nolovi" },
    el("span", { className: "interrogacion", textContent: "?", ariaHidden: "true" }),
    el("span", { className: "bicho-carta__nombre", textContent: "No lo vi" }));
  noLoVi.dataset.animal = "no_vio";
  const grilla = $("#grilla-bichos");
  grilla.replaceChildren(...cartas, noLoVi);
  grilla.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => elegirAnimal(b.dataset.animal)));

  const sel = $("#animal-otro");
  sel.replaceChildren(el("option", { value: "", textContent: "Selecciona…" }),
    ...Object.entries(c.animal_visto).filter(([k]) => k !== "no_vio").map(([v, t]) => el("option", { value: v, textContent: t })));
  sel.onchange = () => { if (sel.value) elegirAnimal(sel.value, true); };

  // Opciones únicas
  const unicos = { tiempo_desde: c.tiempo_desde, zona: c.zonas, cantidad: c.cantidad, dolor: c.dolor, edad: c.edad };
  document.querySelectorAll("#p-sintomas [data-unico]").forEach((cont) => {
    const campo = cont.dataset.unico;
    cont.replaceChildren(...Object.entries(unicos[campo]).map(([v, t]) => {
      const b = chipBoton(t);
      b.dataset.valor = v;
      b.addEventListener("click", () => { estado.resp[campo] = v; marcarUnico(cont, v); });
      return b;
    }));
    marcarUnico(cont, estado.resp[campo]);
  });

  // Opciones múltiples
  const locales = Object.keys(c.sintomas).filter((k) => !ALARMA.includes(k));
  const generales = Object.keys(c.sintomas).filter((k) => ALARMA.includes(k));
  const multi = { local: locales, general: generales };
  document.querySelectorAll("#p-sintomas [data-multiple]").forEach((cont) => {
    const grupo = cont.dataset.multiple;
    const botones = multi[grupo].map((id) => {
      const b = chipBoton(CORTOS[id] || c.sintomas[id], grupo === "general");
      b.dataset.valor = id;
      b.title = c.sintomas[id];
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", () => alternar(cont, grupo, id));
      return b;
    });
    if (grupo === "general") {
      const nada = chipBoton("Nada de esto");
      nada.dataset.valor = "__nada";
      nada.setAttribute("aria-pressed", "false");
      nada.addEventListener("click", () => alternar(cont, grupo, "__nada"));
      botones.push(nada);
    }
    cont.replaceChildren(...botones);
  });

  document.querySelectorAll("#p-sintomas [data-toggle]").forEach((b) => {
    b.setAttribute("aria-pressed", "false");
    if (!b.querySelector("svg")) b.prepend(icono("check"));
    b.onclick = () => {
      const campo = b.dataset.toggle;
      estado.resp[campo] = !estado.resp[campo];
      b.setAttribute("aria-pressed", String(estado.resp[campo]));
    };
  });

  $("#region").replaceChildren(el("option", { value: "", textContent: "Prefiero no decir" }),
    ...Object.entries(c.regiones).map(([v, t]) => el("option", { value: v, textContent: t })));
  $("#notas").value = "";
  $("#alerta-emergencia").hidden = true;
  error("#error-sintomas");
}

function elegirAnimal(id, desdeLista = false) {
  estado.resp.animal_visto = id;
  $("#grilla-bichos").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.animal === id)));
  if (!desdeLista) $("#animal-otro").value = "";
}

function marcarUnico(cont, valor) {
  cont.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.valor === valor)));
}

function alternar(cont, grupo, id) {
  const set = estado.resp[grupo];
  if (id === "__nada") {
    const activo = cont.querySelector('[data-valor="__nada"]').getAttribute("aria-pressed") !== "true";
    set.clear();
    cont.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(activo && b.dataset.valor === "__nada")));
  } else {
    if (set.has(id)) set.delete(id); else set.add(id);
    cont.querySelectorAll("button").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.valor === "__nada" ? false : set.has(b.dataset.valor)));
    });
  }
  if (grupo === "general") {
    $("#alerta-emergencia").hidden = !EMERGENCIA_INMEDIATA.some((s) => set.has(s));
  }
}

$("#btn-cambiar-fotos").addEventListener("click", () => mostrar("p-inicio"));

$("#btn-analizar").addEventListener("click", async () => {
  const r = estado.resp;
  const faltan = [["tiempo_desde", "#b-tiempo", "cuándo apareció"], ["zona", "#b-zona", "la zona del cuerpo"],
    ["edad", "#b-edad", "la edad"]].filter(([k]) => !r[k]);
  if (faltan.length) {
    error("#error-sintomas", `Me falta saber ${faltan.map((f) => f[2]).join(", ")}.`);
    $(faltan[0][1]).scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }
  error("#error-sintomas");
  const cuerpo = {
    tiempo_desde: r.tiempo_desde, animal_visto: r.animal_visto, zona: r.zona, cantidad: r.cantidad, dolor: r.dolor,
    dolor_aumenta: r.dolor_aumenta, sintomas: [...r.local, ...r.general], edad: r.edad, embarazo: r.embarazo,
    region: $("#region").value || null, notas: $("#notas").value.trim(),
  };

  const conFotos = estado.ia && estado.fotos.length > 0;
  const textos = conFotos ? TEXTOS_ANALIZANDO : ["Reviso tus respuestas con las reglas de seguridad.", "Busco señales de alarma."];
  $("#p-analizando h1").textContent = conFotos ? "Estoy revisando tu foto con detalle" : "Estoy revisando tus respuestas";
  mostrar("p-analizando");
  let i = 0;
  $("#txt-analizando").textContent = textos[0];
  const rotar = setInterval(() => { i = (i + 1) % textos.length; $("#txt-analizando").textContent = textos[i]; }, 3500);
  try {
    const res = await api(`/api/casos/${estado.caso.id}/analisis`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo),
    });
    pintarResultado(res);
    mostrar("p-resultado");
  } catch (err) {
    mostrar("p-sintomas");
    error("#error-sintomas", err.message);
  } finally {
    clearInterval(rotar);
  }
});

/* ---------------- Pantalla: resultado ---------------- */

function avatarCausa(id, nombre) {
  const dib = CAUSA_A_BICHO[id];
  if (dib) return dibujo(A.BICHOS[dib], nombre);
  return el("span", { className: "generico", ariaHidden: "true" }, icono("enfoque"));
}

function lista(id, items) {
  $(id).replaceChildren(...items.map((t) => el("li", { textContent: t })));
}

function iconoMision(texto) {
  const t = texto.toLowerCase();
  if (t.includes("lava")) return "agua";
  if (t.includes("marca") || t.includes("lápiz")) return "lapiz";
  if (t.includes("frasco")) return "frasco";
  if (t.includes("anillo") || t.includes("reposo")) return "escudo";
  return "check";
}

function pintarResultado(r) {
  const info = infoGuia();
  const serio = r.urgencia === "emergencia" || r.urgencia === "urgencia";
  $("#res-tarjeta").className = `nivel nivel--${r.urgencia}`;
  $("#res-guia").replaceChildren(dibujo(info.svg(serio ? "preocupada" : "feliz"), `${info.nombre}, tu guía`));
  $("#res-titulo").textContent = r.titulo;
  $("#res-accion").textContent = r.accion;
  $("#res-llamar").hidden = r.urgencia !== "emergencia";
  $("#res-mensaje").textContent = (r.seguimiento ? "Comparé con tu primera revisión. " : "") +
    (MENSAJES[r.urgencia] || MENSAJES.consulta_medica);
  estado.resultadoActual = r;

  const urgente = r.urgencia === "emergencia" || r.urgencia === "urgencia";
  const consulta = urgente ? "servicio de urgencia" : "centro de salud";
  $("#btn-cercanos").href = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(consulta)}`;
  $("#txt-cercanos").textContent = urgente ? "Ver urgencias cercanas" : "Ver centros de salud cercanos";

  const sg = r.seguimiento;
  $("#bloque-comparacion").hidden = !sg;
  if (sg) {
    const filas = [["Cómo la ves", SEG_COMO[sg.como_la_ve]], ["Marca de lápiz", SEG_MARCA[sg.paso_marca]],
      ["Tamaño en la foto", sg.tamano], ["Color en la foto", sg.color], ["Marca en la foto", sg.marca]]
      .filter(([, v]) => v);
    $("#res-comparacion").replaceChildren(...filas.map(([k, v]) =>
      el("li", {}, el("span", { textContent: k }), el("span", { className: "estado", textContent: v }))));
  }
  $("#bloque-seguimiento").hidden = r.urgencia === "emergencia" || estado.seguimientosHechos >= estado.maxSeguimientos;
  $("#chk-recordar").checked = !!(leerCasoGuardado() && estado.caso && leerCasoGuardado().id === estado.caso.id);
  $("#nota-recordar").hidden = true;

  $("#res-plan").hidden = !r.ia_requiere_suscripcion;
  const nc = $("#res-no-concluyente");
  nc.hidden = r.concluyente;
  nc.hidden = r.concluyente || r.ia_requiere_suscripcion;
  nc.textContent = !r.ia_autorizada
    ? "Como elegiste no usar el análisis de fotos con IA, mi recomendación se basa solo en lo que me contaste y es más prudente."
    : r.analisis_ia_disponible
      ? "La foto no me permitió un análisis confiable. Puedes intentarlo otra vez con más luz y más cerca, pero no retrases la consulta."
      : "No pude analizar la foto en este momento, así que mi recomendación se basa en lo que me contaste y es más prudente.";

  const [principal, ...otras] = r.causas_posibles;
  $("#bloque-causa").hidden = !principal;
  if (principal) {
    $("#causa-avatar").replaceChildren(avatarCausa(principal.id, principal.nombre));
    $("#causa-nombre").textContent = principal.nombre;
    const [n, txt] = PROB[principal.probabilidad] || PROB.baja;
    $("#causa-medidor").dataset.n = n;
    $("#causa-prob").textContent = `${txt} (orientativa) · solo un médico puede confirmarlo`;
  }
  $("#bloque-otras").hidden = !otras.length;
  $("#res-otras").replaceChildren(...otras.map((c) => el("li", {},
    caja("", avatarCausa(c.id, c.nombre)),
    el("span", { className: "otras__texto" }, el("b", { textContent: c.nombre }),
      el("span", { textContent: (PROB[c.probabilidad] || PROB.baja)[1] })))));

  $("#bloque-hallazgos").hidden = !r.hallazgos_visuales.length;
  $("#bloque-hallazgos .subtitulo").textContent = sg ? "Lo que cambió en la foto" : "Lo que vi en tu foto";
  lista("#res-hallazgos", r.hallazgos_visuales);
  $("#res-animal").hidden = !r.identificacion_animal;
  $("#res-animal").textContent = r.identificacion_animal ? `Animal en la foto: ${r.identificacion_animal}` : "";

  const sl = r.signos_loxosceles;
  $("#bloque-loxosceles").hidden = !sl;
  if (sl) {
    $("#res-loxosceles").replaceChildren(...Object.entries(SIGNOS).map(([k, t]) => {
      const v = sl[k] || "no_evaluable";
      const ic = el("span", { className: `ic-${v}` }, icono(v === "presente" ? "alerta" : v === "ausente" ? "check" : "enfoque"));
      return el("li", {}, ic, el("span", { textContent: t }), el("span", { className: `estado estado--${v}`, textContent: ESTADO_SIGNO[v] }));
    }));
    $("#res-loxosceles-comentario").textContent = sl.comentario;
  }

  lista("#res-motivos", [...new Set(r.motivos.map((m) => m.texto))]);
  $("#res-cuidados").replaceChildren(...r.primeros_cuidados.map((t) =>
    el("li", {}, el("span", { className: "mision__ic" }, icono(iconoMision(t))), el("span", { textContent: t }))));
  lista("#res-no-hacer", r.no_hacer);
  $("#res-contactos").replaceChildren(...r.contactos.map((c) => el("li", {}, el("a", { href: `tel:${c.telefono}` },
    el("span", {}, el("b", { textContent: c.nombre }), el("small", { textContent: c.detalle })),
    el("span", { className: "llamar" }, icono("telefono"), el("span", { textContent: "Llamar" }))))));
  const fuentes = r.fuentes || [];
  $("#bloque-fuentes").hidden = !fuentes.length;
  $("#res-fuentes").replaceChildren(...fuentes.map((f) => el("li", {},
    el("a", { href: f.url, target: "_blank", rel: "noopener", textContent: f.nombre }))));
  $("#res-aviso").textContent = r.aviso;
  $("#msg-borrado").hidden = true;
  $("#msg-borrado").textContent = "Tus fotos y datos fueron eliminados.";
  $("#btn-borrar").disabled = false;
  $("#btn-descargar").disabled = false;
}

$("#btn-descargar").addEventListener("click", async (e) => {
  const boton = e.currentTarget;
  boton.disabled = true;
  try {
    const resp = await fetch(`/api/casos/${estado.caso.id}/exportar`, { headers: { "X-Caso-Token": estado.caso.token } });
    if (!resp.ok) throw new Error("No se pudieron descargar tus datos (puede que ya se hayan borrado).");
    const url = URL.createObjectURL(await resp.blob());
    const a = el("a", { href: url, download: `rastreo-picaduras-${estado.caso.id.slice(0, 8)}.json` });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (err) {
    $("#msg-borrado").hidden = false;
    $("#msg-borrado").textContent = err.message;
  } finally {
    boton.disabled = !estado.caso;
  }
});

$("#btn-borrar").addEventListener("click", async (e) => {
  const boton = e.currentTarget;
  boton.disabled = true;
  try {
    await api(`/api/casos/${estado.caso.id}`, { method: "DELETE" });
    olvidarCaso(estado.caso.id);
    estado.caso = null;
    $("#btn-descargar").disabled = true;
    $("#bloque-seguimiento").hidden = true;
    $("#msg-borrado").hidden = false;
  } catch (err) {
    boton.disabled = false;
    $("#msg-borrado").hidden = false;
    $("#msg-borrado").textContent = err.message;
  }
});

$("#btn-nuevo").addEventListener("click", () => {
  estado.seguimientosHechos = 0;
  estado.resultadoActual = null;
  estado.fotos.forEach((f) => URL.revokeObjectURL(f.url));
  estado.fotos = [];
  estado.caso = null;
  pintarMiniaturas();
  construirSintomas();
  error("#error-foto");
  mostrar("p-inicio");
});

/* ---------------- Identificar un animal (la foto no se guarda) ---------------- */

function dibujoEspecie(f, etiqueta) {
  if (!f || f.id === "no_identificable" || !A.BICHOS[f.dibujo]) {
    return el("span", { className: "generico", ariaHidden: "true" }, icono("lupa"));
  }
  return dibujo(A.BICHOS[f.dibujo], etiqueta);
}

async function cargarEspecies() {
  if (!estado.especies) estado.especies = await api("/api/especies", { sinCaso: true });
  return estado.especies;
}

function buscarEspecie(id) {
  return (estado.especies || []).find((f) => f.id === id) || null;
}

function construirFichas() {
  $("#lista-especies").replaceChildren(...estado.especies.filter((f) => f.id !== "no_identificable").map((f) => {
    const b = el("button", { type: "button", className: `ficha-carta ficha-carta--${f.peligro}` },
      caja("", dibujoEspecie(f)),
      el("span", { className: "ficha-carta__texto" }, f.nombre, el("small", { textContent: f.etiqueta_peligro })));
    b.addEventListener("click", () => { estado.espHistorial = []; estado.espActual = null; abrirFicha(f.id); });
    return el("li", {}, b);
  }));
}

function actualizarBotonesIdent() {
  const info = estado.catalogo?.identificacion || null;
  const disponible = !!info;
  $("#form-ident").hidden = !disponible;
  $("#ident-no-disponible").hidden = disponible;
  if (info) {
    $("#ident-proveedor").textContent = info.nombre;
    $("#ident-aviso-gratis").hidden = !info.mejora_productos;
  }
  const ok = disponible && $("#consentimiento-ident").checked;
  [["#lbl-ident-camara", "#input-ident-camara"], ["#lbl-ident-galeria", "#input-ident-galeria"]].forEach(([l, i]) => {
    $(l).classList.toggle("is-disabled", !ok);
    $(l).hidden = !disponible;
    $(i).disabled = !ok;
  });
  $("#aviso-ident").hidden = ok || !disponible;
}

async function abrirIdentificar() {
  error("#error-ident");
  estado.espHistorial = [];
  actualizarBotonesIdent();
  mostrar("p-identificar");
  try {
    await cargarEspecies();
    construirFichas();
  } catch (err) {
    error("#error-ident", err.message);
  }
}

function liberarFotoIdent() {
  if (estado.identFotoUrl) URL.revokeObjectURL(estado.identFotoUrl);
  estado.identFotoUrl = null;
}

async function identificarFoto(archivo) {
  error("#error-ident");
  if (!archivo) return;
  if (!archivo.type.startsWith("image/")) { error("#error-ident", "Solo se aceptan imágenes."); return; }
  if (archivo.size > MAX_MB_FOTO * 1024 * 1024) { error("#error-ident", `La foto puede pesar hasta ${MAX_MB_FOTO} MB.`); return; }
  const datos = new FormData();
  datos.append("foto", archivo);
  datos.append("consentimiento_ia", "true");

  $("#p-analizando h1").textContent = "Estoy mirando tu foto";
  mostrar("p-analizando");
  let i = 0;
  $("#txt-analizando").textContent = TEXTOS_IDENTIFICANDO[0];
  const rotar = setInterval(() => {
    i = (i + 1) % TEXTOS_IDENTIFICANDO.length;
    $("#txt-analizando").textContent = TEXTOS_IDENTIFICANDO[i];
  }, 3500);
  try {
    const [r] = await Promise.all([api("/api/identificar", { method: "POST", body: datos, sinCaso: true }),
      cargarEspecies().catch(() => null)]);
    liberarFotoIdent();
    estado.identFotoUrl = URL.createObjectURL(archivo);
    estado.espHistorial = [];
    pintarIdentificacion(r);
    mostrar("p-especie");
  } catch (err) {
    mostrar("p-identificar");
    error("#error-ident", err.message);
  } finally {
    clearInterval(rotar);
  }
}

function pintarCabecera({ ficha, nivel, etiqueta, titulo, etiquetaPeligro }) {
  $("#esp-cabecera").className = `especie especie--${nivel}`;
  $("#esp-dibujo").replaceChildren(dibujoEspecie(ficha, ficha ? ficha.nombre : "Animal sin identificar"));
  $("#esp-etiqueta").textContent = etiqueta;
  $("#esp-titulo").textContent = titulo;
  const cientifico = ficha && ficha.nombre_cientifico;
  $("#esp-cientifico").hidden = !cientifico;
  $("#esp-cientifico").textContent = cientifico || "";
  $("#esp-peligro").hidden = !etiquetaPeligro;
  $("#esp-peligro").textContent = etiquetaPeligro || "";
}

function pintarFichaDetalle(f, conResumen) {
  $("#esp-ficha").hidden = false;
  $("#esp-bloque-resumen").hidden = !conResumen;
  $("#esp-resumen").textContent = f.resumen;
  $("#esp-bloque-reconocer").hidden = !f.como_reconocerla.length;
  lista("#esp-reconocer", f.como_reconocerla);
  $("#esp-bloque-donde").hidden = !f.donde_vive;
  $("#esp-donde").textContent = f.donde_vive;
  $("#esp-encuentras").replaceChildren(...f.si_la_encuentras.map((t) =>
    el("li", {}, el("span", { className: "mision__ic" }, icono(iconoMision(t))), el("span", { textContent: t }))));
  $("#esp-pica").textContent = f.si_te_pica;
  $("#esp-bloque-prevencion").hidden = !f.prevencion.length;
  lista("#esp-prevencion", f.prevencion);
  $("#esp-bloque-fuentes").hidden = !f.fuentes.length;
  $("#esp-fuentes").replaceChildren(...f.fuentes.map((x) => el("li", {},
    el("a", { href: x.url, target: "_blank", rel: "noopener", textContent: x.nombre }))));
}

function limpiarBloquesIdent() {
  ["#esp-foto-bloque", "#esp-bloque-prob", "#esp-bloque-rasgos", "#esp-bloque-otras", "#esp-consejo-foto",
    "#esp-acciones-lesion", "#esp-acciones-plan"].forEach((id) => { $(id).hidden = true; });
  $("#esp-alertas").replaceChildren();
}

function pintarAlertas(alertas) {
  $("#esp-alertas").replaceChildren(...alertas.map((a) => el("div", {
    className: `alerta-especie${a.nivel === "aviso" ? " alerta-especie--aviso" : ""}`, role: "note" },
  el("span", { className: "alerta-especie__ic" }, icono("alerta")),
  el("div", {}, el("p", { className: "alerta-especie__titulo", textContent: a.titulo }), el("p", { textContent: a.texto })))));
}

function abrirFicha(id) {
  const f = buscarEspecie(id);
  if (!f) return;
  if (estado.espActual) estado.espHistorial.push(estado.espActual);
  estado.espActual = { tipo: "ficha", id };
  pintarFicha(f);
  mostrar("p-especie");
}

function pintarFicha(f) {
  limpiarBloquesIdent();
  pintarCabecera({ ficha: f, nivel: f.peligro, etiqueta: "Ficha", titulo: f.nombre, etiquetaPeligro: f.etiqueta_peligro });
  $("#esp-mensaje").textContent = f.resumen;
  pintarFichaDetalle(f, false);
  $("#esp-aviso").textContent = "Información general basada en fuentes públicas. Ante cualquier picadura o duda, consulta a un profesional de salud.";
}

function pintarIdentificacion(r) {
  estado.espActual = { tipo: "ident", r };
  limpiarBloquesIdent();
  $("#esp-foto-bloque").hidden = !estado.identFotoUrl;
  if (estado.identFotoUrl) $("#esp-foto").src = estado.identFotoUrl;

  const p = r.principal;
  const identificado = r.estado === "identificado";
  pintarCabecera({
    ficha: p, nivel: p ? p.peligro : "desconocido", etiqueta: identificado ? "Resultado" : r.estado === "no_concluyente" ? "No es concluyente" : "Aviso",
    titulo: r.titulo, etiquetaPeligro: identificado ? p.etiqueta_peligro : "",
  });
  pintarAlertas(r.alertas || []);
  $("#esp-mensaje").textContent = r.mensaje;
  $("#esp-consejo-foto").hidden = !r.consejo_foto;
  $("#esp-consejo-foto").textContent = r.consejo_foto ? `Para una mejor foto: ${r.consejo_foto}` : "";
  $("#esp-acciones-lesion").hidden = r.estado !== "es_lesion";
  $("#esp-acciones-plan").hidden = r.estado !== "requiere_suscripcion";

  if (r.probabilidad) {
    const [n, txt] = PROB[r.probabilidad] || PROB.baja;
    $("#esp-bloque-prob").hidden = false;
    $("#esp-medidor").dataset.n = n;
    $("#esp-prob").textContent = `${txt} (orientativa) · confianza general: ${r.confianza || "baja"}. ` +
      "Es lo que sugiere una sola foto, no una certeza.";
  }
  $("#esp-bloque-rasgos").hidden = !(r.rasgos_observados || []).length;
  lista("#esp-rasgos", r.rasgos_observados || []);

  const otras = r.otras || [];
  $("#esp-bloque-otras").hidden = !otras.length;
  $("#esp-otras").replaceChildren(...otras.map((o) => {
    const b = el("button", { type: "button" }, caja("", dibujoEspecie(o, o.nombre)),
      el("span", { className: "otras__texto" }, el("b", { textContent: o.nombre }),
        el("span", { textContent: (PROB[o.probabilidad] || PROB.baja)[1] })),
      el("span", { className: "otras__ver", textContent: "Ver ficha" }));
    b.addEventListener("click", () => abrirFicha(o.id));
    return el("li", {}, b);
  }));

  if (p) pintarFichaDetalle(p, identificado);
  else $("#esp-ficha").hidden = true;
  $("#esp-aviso").textContent = r.aviso;
}

function irAPicadura() {
  liberarFotoIdent();
  estado.espActual = null;
  mostrar("p-inicio");
  $("#form-consentimiento").scrollIntoView({ block: "start" });
}

$("#btn-ir-identificar").addEventListener("click", abrirIdentificar);
$("#btn-ident-volver").addEventListener("click", () => mostrar("p-inicio"));
$("#consentimiento-ident").addEventListener("change", actualizarBotonesIdent);
["#input-ident-camara", "#input-ident-galeria"].forEach((id) => $(id).addEventListener("change", (e) => {
  const archivo = e.target.files[0];
  e.target.value = "";
  identificarFoto(archivo);
}));
$("#btn-esp-volver").addEventListener("click", () => {
  const previo = estado.espHistorial.pop();
  if (!previo) { estado.espActual = null; mostrar("p-identificar"); return; }
  estado.espActual = previo;
  if (previo.tipo === "ident") pintarIdentificacion(previo.r);
  else pintarFicha(buscarEspecie(previo.id));
  mostrar("p-especie");
});
$("#btn-esp-otra").addEventListener("click", () => { liberarFotoIdent(); estado.espActual = null; abrirIdentificar(); });
$("#btn-esp-inicio").addEventListener("click", () => { liberarFotoIdent(); estado.espActual = null; mostrar("p-inicio"); });
document.querySelectorAll("[data-ir-picadura]").forEach((b) => b.addEventListener("click", irAPicadura));

/* ---------------- Plan con IA (suscripción mensual, anónima) ---------------- */

function leerPlan() {
  try { return localStorage.getItem(CLAVE_PLAN) || null; } catch (_) { return estado.planMemoria || null; }
}

function guardarPlan(codigo) {
  estado.planMemoria = codigo;
  try {
    if (codigo) localStorage.setItem(CLAVE_PLAN, codigo);
    else localStorage.removeItem(CLAVE_PLAN);
  } catch (_) { /* modo privado: solo en memoria */ }
}

const clp = (n) => `$${Number(n).toLocaleString("es-CL")}`;

async function consultarPlan() {
  estado.planInfo = null;
  if (!leerPlan()) return null;
  try {
    estado.planInfo = await api("/api/suscripcion", { sinCaso: true });
  } catch (err) {
    if (err.status === 404) guardarPlan(null);
  }
  return estado.planInfo;
}

function planVigente() {
  return !!(estado.planInfo && estado.planInfo.vigente);
}

function pintarAvisosPlan() {
  const p = estado.catalogo?.plan_ia;
  const activo = !!(p && p.activo);
  document.querySelectorAll("[data-precio-plan]").forEach((n) => { n.textContent = activo ? clp(p.precio_clp) : ""; });
  $("#nota-plan-ia").hidden = !activo || planVigente();
  $("#burbuja-plan").hidden = !activo;
  if (!activo) return;
  if (planVigente()) {
    const i = estado.planInfo;
    $("#burbuja-plan-titulo").textContent = "Tu Plan con IA está activo";
    $("#burbuja-plan-texto").textContent = `Te quedan ${Math.max(0, i.limite - i.usos_periodo)} análisis con IA en este periodo.`;
    $("#burbuja-plan-boton").textContent = "Ver mi plan";
  } else {
    $("#burbuja-plan-titulo").textContent = "Plan con IA";
    $("#burbuja-plan-texto").textContent = `Por ${clp(p.precio_clp)} al mes, la IA revisa tus fotos buscando señales de araña de rincón. La orientación por síntomas siempre es gratis.`;
    $("#burbuja-plan-boton").textContent = "Ver Plan con IA";
  }
}

function pintarPlan() {
  const p = estado.catalogo.plan_ia;
  const i = estado.planInfo;
  $("#plan-modo-prueba").hidden = !p.modo_prueba;
  $("#plan-limite").textContent = p.limite_mes;
  $("#plan-dias").textContent = p.dias;
  $("#plan-incluye-ident").hidden = !estado.catalogo.identificacion?.requiere_plan;
  $("#plan-estado").hidden = !i;
  $("#btn-plan-olvidar").hidden = !i;
  $("#btn-plan-cancelar").hidden = !(i && i.renueva);
  $("#btn-plan-suscribir").hidden = !!(i && i.vigente && i.renueva);
  $("#txt-plan-suscribir").textContent = i && i.vigente ? "Renovar ahora" : `Suscribirme por ${clp(p.precio_clp)}`;
  if (i) {
    const hasta = i.activa_hasta ? new Date(i.activa_hasta).toLocaleDateString("es-CL") : "";
    const textos = {
      activa: `Activo hasta el ${hasta}. Usaste ${i.usos_periodo} de ${i.limite} análisis con IA.`,
      cancelada: `No se renovará. Puedes usarlo hasta el ${hasta} (${i.usos_periodo} de ${i.limite} análisis usados).`,
      vencida: "Tu plan venció. Puedes renovarlo cuando quieras.",
      pendiente: "Tu pago no se ha confirmado todavía.",
    };
    $("#plan-estado-texto").textContent = textos[i.estado] || "";
    $("#plan-barra").style.width = `${Math.min(100, Math.round((100 * i.usos_periodo) / Math.max(1, i.limite)))}%`;
  }
}

async function abrirPlan() {
  error("#error-plan");
  await consultarPlan();
  pintarPlan();
  mostrar("p-plan");
}

async function suscribirse() {
  error("#error-plan");
  const boton = $("#btn-plan-suscribir");
  boton.disabled = true;
  try {
    let url = "/pago-simulado.html"; // renovar un plan existente (en modo prueba)
    if (!(leerPlan() && estado.planInfo)) {
      const r = await api("/api/suscripcion", { method: "POST", sinCaso: true });
      guardarPlan(r.codigo); // el código nunca viaja en la URL
      url = r.url_pago;
    }
    window.location.href = url;
  } catch (err) {
    error("#error-plan", err.message);
  } finally {
    boton.disabled = false;
  }
}

async function cancelarPlan() {
  error("#error-plan");
  try {
    estado.planInfo = await api("/api/suscripcion/cancelar", { method: "POST", sinCaso: true });
    if (estado.planInfo.estado === "eliminada") { guardarPlan(null); estado.planInfo = null; }
    pintarPlan();
    pintarAvisosPlan();
  } catch (err) {
    error("#error-plan", err.message);
  }
}

function olvidarPlan() {
  guardarPlan(null);
  estado.planInfo = null;
  pintarPlan();
  pintarAvisosPlan();
}

document.querySelectorAll("[data-ir-plan]").forEach((b) => b.addEventListener("click", () => {
  estado.volverDesdePlan = document.querySelector(".pantalla:not([hidden])")?.id || "p-inicio";
  abrirPlan();
}));
$("#btn-plan-volver").addEventListener("click", () => { pintarAvisosPlan(); mostrar(estado.volverDesdePlan || "p-inicio"); });
$("#btn-plan-suscribir").addEventListener("click", suscribirse);
$("#btn-plan-cancelar").addEventListener("click", cancelarPlan);
$("#btn-plan-olvidar").addEventListener("click", olvidarPlan);

/* ---------------- Caso guardado en el teléfono (opcional) ---------------- */

function leerCasoGuardado() {
  try {
    const c = JSON.parse(localStorage.getItem(CLAVE_CASO) || "null");
    if (c && typeof c.id === "string" && typeof c.token === "string" && /^[a-f0-9]{32}$/.test(c.id)) return c;
  } catch (_) { /* sin almacenamiento */ }
  return null;
}

function guardarCaso(activo) {
  try {
    if (activo && estado.caso) {
      localStorage.setItem(CLAVE_CASO, JSON.stringify({ id: estado.caso.id, token: estado.caso.token }));
    } else {
      olvidarCaso();
    }
  } catch (_) { /* modo privado: el seguimiento solo funciona en esta sesión */ }
}

function olvidarCaso(id) {
  try {
    const c = leerCasoGuardado();
    if (!id || (c && c.id === id)) localStorage.removeItem(CLAVE_CASO);
  } catch (_) { /* nada */ }
}

function textoHoras(h) {
  if (h < 1) return "hace menos de una hora";
  const n = Math.round(h);
  return `hace ${n} ${n === 1 ? "hora" : "horas"}`;
}

async function revisarCasoGuardado() {
  const guardado = leerCasoGuardado();
  if (!guardado) return;
  try {
    const resp = await fetch(`/api/casos/${guardado.id}`, { headers: { "X-Caso-Token": guardado.token } });
    if (resp.status === 404) { olvidarCaso(); return; }
    if (!resp.ok) return;
    const info = await resp.json();
    if (!info.puede_seguimiento) return;
    estado.casoGuardado = { ...guardado, info };
    $("#banner-seguimiento-texto").textContent =
      `Tu primera revisión fue ${textoHoras(info.horas_desde_creacion)}. Compara con una foto nueva para saber si cambió.`;
    $("#banner-seguimiento").hidden = false;
  } catch (_) { /* sin conexión: no se muestra el aviso */ }
}

$("#btn-banner-olvidar").addEventListener("click", () => {
  olvidarCaso();
  estado.casoGuardado = null;
  $("#banner-seguimiento").hidden = true;
});

$("#btn-banner-seguir").addEventListener("click", () => {
  const g = estado.casoGuardado;
  if (!g) return;
  estado.caso = { id: g.id, token: g.token };
  estado.seguimientosHechos = g.info.seguimientos_realizados;
  abrirSeguimiento({ ia: g.info.consentimiento_ia, tieneFotos: g.info.tiene_fotos, horas: g.info.horas_desde_creacion,
    fotosLocales: [] });
});

/* ---------------- Seguimiento ---------------- */

const SEG_COMO = { peor: "Peor", igual: "Igual", mejor: "Mejor", no_se: "No sé" };
const SEG_MARCA = { si: "Sí, la pasó", no: "No", no_marque: "No la marqué" };

function abrirSeguimiento({ ia, tieneFotos, horas, fotosLocales }) {
  estado.seg = { ia, fotos: [], resp: { como_la_ve: null, paso_marca: null, sintomas: new Set() } };
  $("#seg-horas").textContent = horas >= 1
    ? `Tu primera revisión fue ${textoHoras(horas)}.` : "Puedes volver en 12 a 24 horas para una comparación más útil.";
  const conFotos = ia && tieneFotos;
  $("#seg-antes-burbuja").hidden = !conFotos;
  $("#seg-acciones-foto").hidden = !ia;
  $("#seg-consejo").innerHTML = "";
  $("#seg-consejo").append(...(ia
    ? [document.createTextNode("Ahora toma una foto nueva "), el("b", { textContent: "igual que la primera" }),
      document.createTextNode(": misma distancia, misma luz y con la marca de lápiz visible.")]
    : [document.createTextNode("Como elegiste no usar la IA, te preguntaré cómo la ves. No necesitas foto.")]));
  $("#seg-antes").replaceChildren();
  if (conFotos) {
    if (fotosLocales.length) {
      $("#seg-antes").append(...fotosLocales.map((f, i) => el("img", { src: f.url, alt: `Primera revisión, foto ${i + 1}` })));
    } else {
      fetch(`/api/casos/${estado.caso.id}/fotos/0`, { headers: { "X-Caso-Token": estado.caso.token } })
        .then((r) => (r.ok ? r.blob() : null))
        .then((b) => { if (b) $("#seg-antes").append(el("img", { src: URL.createObjectURL(b), alt: "Primera revisión" })); })
        .catch(() => {});
    }
  }
  construirSeguimiento();
  pintarMiniaturasSeg();
  error("#error-seg");
  mostrar("p-seguimiento");
}

function construirSeguimiento() {
  const r = estado.seg.resp;
  const unicos = { como_la_ve: SEG_COMO, paso_marca: SEG_MARCA };
  document.querySelectorAll("[data-seg-unico]").forEach((cont) => {
    const campo = cont.dataset.segUnico;
    cont.replaceChildren(...Object.entries(unicos[campo]).map(([v, t]) => {
      const b = chipBoton(t);
      b.dataset.valor = v;
      b.addEventListener("click", () => { r[campo] = v; marcarUnico(cont, v); error("#error-seg"); });
      return b;
    }));
    marcarUnico(cont, null);
  });
  const c = estado.catalogo;
  const cont = $("#seg-sintomas");
  const orden = [...Object.keys(c.sintomas).filter((k) => !ALARMA.includes(k)), ...ALARMA.filter((k) => k in c.sintomas)];
  cont.replaceChildren(...orden.map((id) => {
    const b = chipBoton(CORTOS[id] || c.sintomas[id], ALARMA.includes(id));
    b.dataset.valor = id;
    b.title = c.sintomas[id];
    b.setAttribute("aria-pressed", "false");
    b.addEventListener("click", () => {
      if (r.sintomas.has(id)) r.sintomas.delete(id); else r.sintomas.add(id);
      b.setAttribute("aria-pressed", String(r.sintomas.has(id)));
      $("#seg-alerta-emergencia").hidden = !EMERGENCIA_INMEDIATA.some((s) => r.sintomas.has(s));
    });
    return b;
  }));
  $("#seg-alerta-emergencia").hidden = true;
}

function pintarMiniaturasSeg() {
  const seg = estado.seg;
  $("#seg-miniaturas").replaceChildren(...seg.fotos.map((f, i) => {
    const quitar = el("button", { type: "button", ariaLabel: `Quitar foto ${i + 1}` }, icono("x"));
    quitar.addEventListener("click", () => { URL.revokeObjectURL(f.url); seg.fotos.splice(i, 1); pintarMiniaturasSeg(); });
    return el("li", {}, el("img", { src: f.url, alt: `Foto nueva ${i + 1}` }), quitar);
  }));
  const max = estado.catalogo?.max_fotos ?? 3;
  $("#seg-lbl-camara").classList.toggle("btn--primario", seg.fotos.length === 0);
  $("#seg-lbl-camara").classList.toggle("btn--borde", seg.fotos.length > 0);
  ["#seg-input-camara", "#seg-input-galeria"].forEach((id) => { $(id).disabled = seg.fotos.length >= max; });
}

["#seg-input-camara", "#seg-input-galeria"].forEach((id) => $(id).addEventListener("change", (e) => {
  const max = estado.catalogo?.max_fotos ?? 3;
  for (const f of e.target.files) {
    if (estado.seg.fotos.length >= max) break;
    if (f.type.startsWith("image/")) estado.seg.fotos.push({ archivo: f, url: URL.createObjectURL(f) });
  }
  e.target.value = "";
  pintarMiniaturasSeg();
}));

$("#btn-seg-volver").addEventListener("click", () => mostrar(estado.resultadoActual ? "p-resultado" : "p-inicio"));

$("#btn-comparar").addEventListener("click", async () => {
  const seg = estado.seg;
  const faltan = [["como_la_ve", "#b-seg-como", "cómo la ves"], ["paso_marca", "#b-seg-marca", "si pasó la marca"]]
    .filter(([k]) => !seg.resp[k]);
  if (faltan.length) {
    error("#error-seg", `Me falta saber ${faltan.map((f) => f[2]).join(" y ")}.`);
    $(faltan[0][1]).scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }
  if (seg.ia && !seg.fotos.length) {
    error("#error-seg", "Agrega una foto nueva para comparar.");
    $("#seg-acciones-foto").scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }
  error("#error-seg");
  const datos = new FormData();
  datos.append("datos", JSON.stringify({ como_la_ve: seg.resp.como_la_ve, paso_marca: seg.resp.paso_marca,
    sintomas: [...seg.resp.sintomas] }));
  if (seg.ia) seg.fotos.forEach((f) => datos.append("fotos", f.archivo));
  $("#p-analizando h1").textContent = seg.ia ? "Estoy comparando tus fotos" : "Estoy revisando cómo sigue tu lesión";
  $("#txt-analizando").textContent = "Comparo con tu primera revisión.";
  mostrar("p-analizando");
  try {
    const res = await api(`/api/casos/${estado.caso.id}/seguimiento`, { method: "POST", body: datos });
    estado.seguimientosHechos += 1;
    $("#banner-seguimiento").hidden = true;
    pintarResultado(res);
    mostrar("p-resultado");
  } catch (err) {
    mostrar("p-seguimiento");
    error("#error-seg", err.message);
  }
});

/* ---------------- Recordatorio de calendario (sin servidor: archivo .ics) ---------------- */

function fechaIcs(d) {
  return d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
}

$("#btn-calendario").addEventListener("click", () => {
  $("#nota-recordar").hidden = $("#chk-recordar").checked;
  // 12 h después; si cae de noche (22:00 a 08:00), a las 9:00 siguientes: sigue dentro de la ventana de 12 a 24 h
  const inicio = new Date(Date.now() + 12 * 3600 * 1000);
  if (inicio.getHours() >= 22 || inicio.getHours() < 8) {
    if (inicio.getHours() >= 22) inicio.setDate(inicio.getDate() + 1);
    inicio.setHours(9, 0, 0, 0);
  }
  const fin = new Date(inicio.getTime() + 30 * 60 * 1000);
  const ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Rastreo de Picaduras//ES", "CALSCALE:GREGORIAN",
    "BEGIN:VEVENT", `UID:${crypto.randomUUID()}@rastreo-picaduras`, `DTSTAMP:${fechaIcs(new Date())}`,
    `DTSTART:${fechaIcs(inicio)}`, `DTEND:${fechaIcs(fin)}`, "SUMMARY:Revisar la lesión: foto de seguimiento",
    "DESCRIPTION:Abre Rastreo de Picaduras y toma una foto nueva igual que la primera. Si empeora antes\\, consulta sin esperar.",
    `URL:${location.origin}/`, "BEGIN:VALARM", "TRIGGER:PT0M", "ACTION:DISPLAY", "DESCRIPTION:Foto de seguimiento",
    "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].join("\r\n");
  const url = URL.createObjectURL(new Blob([ics], { type: "text/calendar" }));
  const a = el("a", { href: url, download: "recordatorio-seguimiento.ics" });
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

$("#chk-recordar").addEventListener("change", (e) => {
  guardarCaso(e.target.checked);
  $("#nota-recordar").hidden = true;
});

$("#btn-seguir-ahora").addEventListener("click", () => {
  abrirSeguimiento({ ia: estado.ia, tieneFotos: estado.fotos.length > 0, horas: 0, fotosLocales: estado.fotos });
});

/* ---------------- Arranque ---------------- */

async function iniciar() {
  pintarIconos();
  $("#tira-bichos").replaceChildren(...[["arana", "Araña de rincón"], ["arana_trigo", "Araña del trigo"],
    ["zancudo", "Zancudos"], ["abeja", "Abejas y avispas"], ["perro", "Perros y gatos"], ["murcielago", "Murciélagos"]]
    .map(([k, nombre]) => el("li", { className: "tira-bichos__item" }, caja("", dibujo(A.BICHOS[k])),
      el("span", { textContent: nombre }))));
  construirGuias();
  construirEditor();
  try {
    estado.catalogo = await api("/api/catalogo");
  } catch (err) {
    document.querySelector("main").prepend(el("p", { className: "error",
      textContent: "No se pudo cargar la app. Revisa tu conexión. Si es urgente, llama al 131." }));
    return;
  }
  document.querySelectorAll("[data-retencion]").forEach((n) => { n.textContent = estado.catalogo.retencion_horas; });
  estado.maxSeguimientos = estado.catalogo.max_seguimientos ?? 2;
  construirSintomas();
  actualizarBotonesFoto();
  pintarGuia();
  await consultarPlan();
  pintarAvisosPlan();
  if (estado.guia) mostrar("p-inicio");
  else abrirSelectorGuia(null);
  revisarCasoGuardado();
  if (location.hash === "#plan" && estado.catalogo.plan_ia?.activo) {
    history.replaceState(null, "", location.pathname);
    estado.volverDesdePlan = "p-inicio";
    abrirPlan();
  }
}

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => { /* la app funciona igual sin él */ });
}

iniciar();
