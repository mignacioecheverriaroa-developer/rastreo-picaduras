"""Rutas HTTP. Solo traducen HTTP <-> servicios; la lógica vive en servicios.py y triage.py."""
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Request, Response, UploadFile, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

import logging

from app import catalogo, especies, identificacion, imagenes, servicios, suscripciones
from app.analizador import AnalisisNoDisponible
from app.config import Settings
from app.db import get_session
from app.imagenes import ImagenInvalida
from app.schemas import CasoCreado, EstadoCaso, Resultado, ResultadoIdentificacion, SeguimientoEntrada, Sintomas

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api")

DbDep = Annotated[Session, Depends(get_session)]
TokenDep = Annotated[str | None, Header(alias="X-Caso-Token")]
SuscripcionDep = Annotated[str | None, Header(alias="X-Suscripcion")]


def get_cfg(request: Request) -> Settings:
    return request.app.state.cfg


CfgDep = Annotated[Settings, Depends(get_cfg)]


def _caso(db: Session, cfg: Settings, caso_id: str, token: str | None):
    try:
        return servicios.obtener_caso(db, cfg, caso_id, token)
    except servicios.CasoNoEncontrado:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Caso no encontrado o expirado") from None


@router.get("/salud")
def salud(request: Request) -> dict:
    return {"ok": True, "analisis_ia": type(request.app.state.analizador).__name__ != "AnalizadorDeshabilitado"}


@router.get("/catalogo")
def obtener_catalogo(request: Request, cfg: CfgDep) -> dict:
    return {
        "identificacion": request.app.state.proveedor_identificacion,
        "plan_ia": _plan(request, cfg),
        "sintomas": catalogo.SINTOMAS, "animal_visto": catalogo.ANIMAL_VISTO,
        "tiempo_desde": catalogo.TIEMPO_DESDE, "zonas": catalogo.ZONAS, "dolor": catalogo.DOLOR,
        "cantidad": catalogo.CANTIDAD, "edad": catalogo.EDAD, "regiones": catalogo.REGIONES,
        "contactos": catalogo.CONTACTOS, "max_fotos": cfg.max_fotos, "retencion_horas": cfg.retencion_horas,
        "max_seguimientos": cfg.max_seguimientos,
        "version_consentimiento": cfg.version_consentimiento,
    }


@router.get("/legal")
def legal(request: Request, cfg: CfgDep) -> dict:
    """Datos del responsable y del tratamiento para las páginas legales (deber de información)."""
    return {
        "responsable": {"nombre": cfg.responsable_nombre, "rut": cfg.responsable_rut,
                        "domicilio": cfg.responsable_domicilio, "contacto": cfg.contacto_privacidad},
        "retencion_horas": cfg.retencion_horas, "version_consentimiento": cfg.version_consentimiento,
        "proveedor_ia": "Anthropic, PBC (Estados Unidos)", "modelo_ia": cfg.modelo_ia,
        "proveedor_identificacion": (request.app.state.proveedor_identificacion or {}).get(
            "nombre", "Ninguno (función desactivada)"),
        "precio_plan": f"${cfg.precio_mensual_clp:,}".replace(",", ".") if cfg.cobro_ia else "No disponible por ahora",
        "limite_plan": str(cfg.limite_analisis_mes), "dias_plan": str(cfg.dias_suscripcion),
    }


@router.post("/casos", status_code=status.HTTP_201_CREATED)
def crear_caso(
    request: Request, db: DbDep, cfg: CfgDep,
    fotos: Annotated[list[UploadFile] | None, File(description="1 a 3 fotos: lesión, distancia y/o el animal")] = None,
    consentimiento: Annotated[bool, Form()] = False,
    consentimiento_ia: Annotated[bool, Form()] = False,
) -> CasoCreado:
    fotos = fotos or []
    if not consentimiento:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Debes aceptar el consentimiento para continuar")
    if consentimiento_ia and not 1 <= len(fotos) <= cfg.max_fotos:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Envía entre 1 y {cfg.max_fotos} fotos")
    if not consentimiento_ia and fotos:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Sin autorización para el análisis con IA no se reciben fotos")

    contenidos = _leer_fotos(fotos, cfg)
    try:
        caso, token = servicios.crear_caso(db, cfg, request.app.state.cifrador, contenidos, consentimiento_ia)
    except ImagenInvalida as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from None
    return CasoCreado(id=caso.id, token=token, expira_en_horas=cfg.retencion_horas)


@router.post("/casos/{caso_id}/analisis")
def analizar(caso_id: str, sintomas: Sintomas, request: Request, db: DbDep, cfg: CfgDep,
             token: TokenDep = None, codigo_plan: SuscripcionDep = None) -> Resultado:
    caso = _caso(db, cfg, caso_id, token)
    ip = request.client.host if request.client else "desconocida"
    if not request.app.state.limitador.permitir(ip):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Demasiados análisis seguidos. Si es urgente, llama al 131 o acude a urgencia.")
    sus, habilitada = _ia_pagada(db, cfg, codigo_plan)
    try:
        resultado = servicios.analizar_caso(db, cfg, request.app.state.cifrador, caso, sintomas,
                                            request.app.state.analizador, ia_habilitada=habilitada)
    except servicios.EstadoInvalido as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from None
    if sus is not None and resultado.analisis_ia_disponible:
        suscripciones.consumir(db, sus)  # solo se descuenta si la IA entregó un análisis
    return resultado


def _ia_pagada(db: Session, cfg: Settings, codigo: str | None):
    """(suscripción a descontar, IA habilitada). Sin cobro activo la IA no exige plan."""
    if not cfg.cobro_ia:
        return None, True
    sus = suscripciones.por_token(db, codigo)
    return (sus, True) if suscripciones.con_cupo(sus, cfg) else (None, False)


def _leer_fotos(fotos: list[UploadFile], cfg: Settings) -> list[bytes]:
    limite = cfg.max_mb_por_foto * 1024 * 1024
    contenidos = []
    for f in fotos:
        datos = f.file.read(limite + 1)
        if len(datos) > limite:
            raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                                f"Cada foto puede pesar hasta {cfg.max_mb_por_foto} MB")
        contenidos.append(datos)
    return contenidos


@router.get("/casos/{caso_id}")
def ver_caso(caso_id: str, db: DbDep, cfg: CfgDep, token: TokenDep = None) -> EstadoCaso:
    caso = _caso(db, cfg, caso_id, token)
    ultimo = servicios.ultimo_resultado(caso)
    return EstadoCaso(
        id=caso.id, estado=caso.estado,
        resultado=Resultado.model_validate(caso.resultado) if caso.resultado else None,
        ultimo_resultado=Resultado.model_validate(ultimo) if ultimo else None,
        horas_desde_creacion=round(servicios.horas_desde(caso), 1),
        seguimientos_realizados=len(caso.seguimientos or []),
        puede_seguimiento=servicios.puede_seguimiento(cfg, caso),
        tiene_fotos=bool(caso.fotos), consentimiento_ia=caso.consentimiento_ia)


@router.get("/casos/{caso_id}/fotos/{indice}")
def ver_foto(caso_id: str, indice: int, request: Request, db: DbDep, cfg: CfgDep, token: TokenDep = None) -> Response:
    """Foto de la primera revisión, para compararla en el seguimiento. Solo con el token del caso."""
    caso = _caso(db, cfg, caso_id, token)
    try:
        datos = servicios.foto_inicial(cfg, request.app.state.cifrador, caso, indice)
    except servicios.CasoNoEncontrado:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Foto no encontrada") from None
    return Response(datos, media_type="image/jpeg")


@router.post("/casos/{caso_id}/seguimiento")
def seguimiento(
    caso_id: str, request: Request, db: DbDep, cfg: CfgDep,
    datos: Annotated[str, Form(description="JSON con como_la_ve, paso_marca y sintomas")],
    fotos: Annotated[list[UploadFile] | None, File()] = None,
    token: TokenDep = None, codigo_plan: SuscripcionDep = None,
) -> Resultado:
    caso = _caso(db, cfg, caso_id, token)
    fotos = fotos or []
    if len(fotos) > cfg.max_fotos:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Envía hasta {cfg.max_fotos} fotos")
    try:
        entrada = SeguimientoEntrada.model_validate_json(datos)
    except ValidationError:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Datos de seguimiento inválidos") from None
    ip = request.client.host if request.client else "desconocida"
    if not request.app.state.limitador.permitir(ip):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Demasiados análisis seguidos. Si es urgente, llama al 131 o acude a urgencia.")
    sus, habilitada = _ia_pagada(db, cfg, codigo_plan)
    try:
        resultado = servicios.agregar_seguimiento(db, cfg, request.app.state.cifrador, caso,
                                                  _leer_fotos(fotos, cfg), entrada, request.app.state.analizador,
                                                  ia_habilitada=habilitada)
    except servicios.EstadoInvalido as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from None
    except ImagenInvalida as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from None
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from None
    if sus is not None and resultado.seguimiento and resultado.analisis_ia_disponible:
        suscripciones.consumir(db, sus)
    return resultado


@router.get("/casos/{caso_id}/exportar")
def exportar_caso(caso_id: str, request: Request, db: DbDep, cfg: CfgDep, token: TokenDep = None) -> JSONResponse:
    """Acceso y portabilidad: descarga de todos los datos del caso en JSON."""
    caso = _caso(db, cfg, caso_id, token)
    return JSONResponse(servicios.exportar_caso(cfg, request.app.state.cifrador, caso),
                        headers={"Content-Disposition": f'attachment; filename="rastreo-picaduras-{caso.id[:8]}.json"'})


@router.delete("/casos/{caso_id}", status_code=status.HTTP_204_NO_CONTENT)
def borrar_caso(caso_id: str, db: DbDep, cfg: CfgDep, token: TokenDep = None) -> Response:
    servicios.borrar_caso(db, cfg, _caso(db, cfg, caso_id, token))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/especies")
def listar_especies() -> list[dict]:
    """Fichas de especies (se pueden consultar sin foto y sin IA)."""
    return [especies.ficha(e) for e in especies.ESPECIES]


@router.post("/identificar")
def identificar(
    request: Request, cfg: CfgDep,
    foto: Annotated[UploadFile, File(description="Una foto del animal (araña, insecto u otro)")],
    db: DbDep, consentimiento_ia: Annotated[bool, Form()] = False, codigo_plan: SuscripcionDep = None,
) -> ResultadoIdentificacion:
    """Identifica el animal de una foto. No crea caso ni guarda nada: la foto se normaliza (sin EXIF ni GPS),
    se envía al proveedor de IA y se descarta al terminar la respuesta."""
    if not consentimiento_ia:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Para identificar con IA debes autorizar el envío de la foto")
    datos = _leer_fotos([foto], cfg)[0]
    try:
        normalizada = imagenes.normalizar(datos, cfg.lado_max_px)
    except ImagenInvalida as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from None
    ip = request.client.host if request.client else "desconocida"
    if not request.app.state.limitador.permitir(ip):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Demasiadas fotos seguidas. Espera un rato o busca el animal en las fichas.")
    sus = None
    if (request.app.state.proveedor_identificacion or {}).get("requiere_plan"):
        sus, habilitada = _ia_pagada(db, cfg, codigo_plan)
        if not habilitada:
            return identificacion.requiere_plan()
    try:
        ia = request.app.state.identificador.identificar(normalizada)
    except AnalisisNoDisponible as e:
        log.info("Identificación sin IA: %s", e)
        ia = None
    finally:
        del datos, normalizada
    if sus is not None and ia is not None:
        suscripciones.consumir(db, sus)
    return identificacion.construir(ia)


# ------------------------------------------------------------------ Plan con IA (suscripción mensual)

def _plan(request: Request, cfg: Settings) -> dict:
    proveedor = request.app.state.proveedor_pago
    return {"activo": cfg.cobro_ia, "precio_clp": cfg.precio_mensual_clp, "limite_mes": cfg.limite_analisis_mes,
            "dias": cfg.dias_suscripcion, "modo_prueba": bool(proveedor and proveedor.modo_prueba)}


def _sus_o_404(db: Session, codigo: str | None):
    sus = suscripciones.por_token(db, codigo)
    if sus is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No encontré un Plan con IA con ese código")
    return sus


@router.post("/suscripcion", status_code=status.HTTP_201_CREATED)
def crear_suscripcion(request: Request, db: DbDep, cfg: CfgDep) -> dict:
    """Crea un plan pendiente de pago. El código se muestra una sola vez y queda solo en el teléfono."""
    proveedor = request.app.state.proveedor_pago
    if not cfg.cobro_ia or proveedor is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "El Plan con IA no está disponible")
    ip = request.client.host if request.client else "desconocida"
    if not request.app.state.limitador.permitir(ip):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Demasiados intentos. Espera un rato.")
    sus, codigo = suscripciones.crear(db, cfg, proveedor.nombre)
    return {"codigo": codigo, "url_pago": proveedor.url_pago(sus.id, sus.monto_clp), **_plan(request, cfg)}


@router.get("/suscripcion")
def ver_suscripcion(db: DbDep, cfg: CfgDep, codigo_plan: SuscripcionDep = None) -> dict:
    return suscripciones.estado_publico(_sus_o_404(db, codigo_plan), cfg)


@router.post("/suscripcion/cancelar")
def cancelar_suscripcion(db: DbDep, cfg: CfgDep, codigo_plan: SuscripcionDep = None) -> dict:
    sus = _sus_o_404(db, codigo_plan)
    suscripciones.cancelar(db, sus)
    return {"estado": "eliminada"} if sus.estado == "pendiente" else suscripciones.estado_publico(sus, cfg)


@router.post("/pagos/simulado/confirmar")
def confirmar_pago_simulado(request: Request, db: DbDep, cfg: CfgDep, codigo_plan: SuscripcionDep = None) -> dict:
    """Solo en modo prueba: simula que el proveedor confirmó el pago. Con un proveedor real, la activación llega
    únicamente por su notificación firmada (webhook)."""
    proveedor = request.app.state.proveedor_pago
    if proveedor is None or not proveedor.modo_prueba:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No disponible")
    sus = _sus_o_404(db, codigo_plan)
    suscripciones.activar(db, cfg, sus, referencia=f"simulado-{sus.id[:8]}")
    return suscripciones.estado_publico(sus, cfg)

