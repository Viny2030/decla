"""
api/main.py
━━━━━━━━━━━
API FastAPI — Monitor DDJJ
"""

import json
import os
from pathlib import Path
from typing import Optional
from datetime import datetime

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse

from api.red_pasos import armar_red

BASE_DIR  = Path(__file__).resolve().parent.parent
PROC_DIR  = BASE_DIR / "data" / "processed"
FRONT_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="Monitor DDJJ",
    description="Análisis de riesgo en Declaraciones Juradas Patrimoniales — Argentina",
    version="2.1.0",
    # v2.1.0: /api/poder/{poder} serializa "datos" en formato columnar
    # compacto (ver _rec_compact) para arreglar el hang de "Cargando
    # datos..." en EJECUTIVO (~65k filas -> 43.7MB en formato "records").
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET","POST"], allow_headers=["*"])


# ── Helpers ───────────────────────────────────────────────────────────────

def _palabras(texto) -> frozenset:
    return frozenset(str(texto).upper().replace(",", " ").split())


def _sin_nombre_propio(df: pd.DataFrame) -> pd.DataFrame:
    """Algunas DDJJ traen en 'organismo' el nombre del propio declarante. Ese
    campo queda vacio (organismo desconocido) para que no figure como tal."""
    for col_nombre in ("funcionario_apellido_nombre", "nombre_funcionario"):
        if "organismo" in df.columns and col_nombre in df.columns:
            propio = [
                isinstance(o, str) and isinstance(n, str) and _palabras(o) == _palabras(n)
                for o, n in zip(df["organismo"], df[col_nombre])
            ]
            if any(propio):
                df.loc[propio, "organismo"] = None
    return df


def _csv(nombre: str) -> pd.DataFrame:
    p = PROC_DIR / nombre
    return _sin_nombre_propio(pd.read_csv(p, low_memory=False)) if p.exists() else pd.DataFrame()


def _rec(df: pd.DataFrame) -> list[dict]:
    return json.loads(df.to_json(orient="records", force_ascii=False))


# Columnas que el frontend realmente lee de scoring_riesgo.csv (ver
# renderTabla/renderKPIs/filtrar/abrirFicha en frontend/index.html). El resto
# (sector, desde, total_ingreso_neto_c1234, ingresos_neto_gastos, tc_ant_usd,
# opacidad_ratio, fuga_ratio) no se usan en ningun lado del frontend y solo
# inflan el payload.
_POR_PODER_COLS = [
    "cuit", "funcionario_apellido_nombre", "organismo", "cargo", "anio",
    "total_bienes_inicio", "total_bienes_final", "pn_actual", "pn_ant",
    "ingresos", "delta_pn", "tc_conversion_usd", "ivpi", "ivpi_bandera",
    "opacidad_bandera", "fuga_bandera", "score_riesgo", "nivel_riesgo",
    "opacidad_ratio", "fuga_ratio", "efectivo_usd", "exterior_usd", "ivpi_motivo",
]


def _rec_compact(df: pd.DataFrame, columns: list[str] | None = None) -> dict:
    """
    Serializa un DataFrame como {"columns": [...], "rows": [[...], ...]}
    en vez de la lista de objetos ({col: val, ...} por fila) que arma _rec().

    _rec()/orient="records" repite el nombre de CADA columna en CADA fila.
    Para /api/poder/EJECUTIVO (~65.000 filas x 24 columnas) eso agrega
    ~25 millones de caracteres de puro nombre-de-columna repetido al JSON,
    y es la causa real de que esa llamada tarde 7-10s+ en el navegador
    (fetch + parseo) -- lo que el frontend termina mostrando como
    "Cargando datos..." indefinido, aunque el backend ya respondio 200.
    Formato columnar + proyectar solo las columnas usadas por el frontend
    (ver _POR_PODER_COLS) corta ese payload a menos de la mitad sin perder
    un solo registro (sigue viniendo el dataset completo, para no romper
    la busqueda/filtrado del lado del cliente sobre todos los declarantes).
    """
    cols = [c for c in (columns or df.columns.tolist()) if c in df.columns]
    sub = df[cols] if columns else df
    raw = json.loads(sub.to_json(orient="split", index=False, force_ascii=False))
    return {"columns": raw["columns"], "rows": raw["data"]}


def _col(df: pd.DataFrame, candidatos: list[str]) -> str | None:
    for c in candidatos:
        if c in df.columns:
            return c
    return None


def _norm_cuit(v) -> str:
    """Normaliza un CUIT a string de solo dígitos: maneja notación científica,
    guiones y '.0' final. Igual criterio que norm_cuit() en /api/historico."""
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    s = str(v).strip().replace("-", "")
    if "e+" in s.lower() or "e-" in s.lower():
        try:
            s = str(int(float(s)))
        except (ValueError, OverflowError):
            return ""
    if s.endswith(".0"):
        s = s[:-2]
    return s


def _mask_poder(df: pd.DataFrame, poder: str) -> pd.Series:
    """
    Usa el campo 'poder' generado por enriquecer_poder() en fase1.
    Fallback a keywords en organismo si el campo no existe.
    """
    # Usar campo 'poder' si existe (generado por fase1_etl.py)
    if "poder" in df.columns:
        return df["poder"].str.upper().fillna("EJECUTIVO") == poder.upper()

    # Fallback legacy por organismo
    org = df.get("organismo", pd.Series(dtype=str)).str.upper().fillna("")
    if poder == "EJECUTIVO":
        return ~org.str.contains("SENADO|DIPUTADOS|LEGISLAT|CONGRESO|JUDICIAL|TRIBUNAL|MAGISTRATURA|DEFENSOR|FISCAL")
    if poder == "LEGISLATIVO":
        return org.str.contains("SENADO|DIPUTADOS|LEGISLAT|CONGRESO")
    if poder == "JUDICIAL":
        return org.str.contains("JUDICIAL|TRIBUNAL|MAGISTRATURA|DEFENSOR|FISCAL")
    return pd.Series(True, index=df.index)


# ── Dashboard ─────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def dashboard():
    p = FRONT_DIR / "index.html"
    if p.exists():
        return p.read_text(encoding="utf-8")
    return "<h1>Monitor DDJJ</h1><p>Corré el pipeline para generar los datos.</p>"


@app.get("/red", include_in_schema=False)
def pagina_red():
    return FileResponse(FRONT_DIR / "red_pasos.html", media_type="text/html")


@app.get("/inocencia_overlay.js")
def inocencia_overlay_js():
    p = FRONT_DIR / "inocencia_overlay.js"
    if not p.exists():
        raise HTTPException(404, "inocencia_overlay.js no encontrado")
    return FileResponse(p, media_type="application/javascript")


# ── Resumen general ───────────────────────────────────────────────────────

@app.get("/api/resumen")
def resumen():
    sc  = _csv("scoring_riesgo.csv")
    c1  = _csv("alertas_conflicto.csv")
    c2  = _csv("alertas_puertas_giratorias.csv")
    ml  = _csv("anomalias_ml.csv")
    ind = _csv("indicadores_internacionales.csv")

    dist_f3  = sc["nivel_riesgo"].value_counts().to_dict() if not sc.empty and "nivel_riesgo" in sc.columns else {}
    dist_int = ind["nivel_internacional"].value_counts().to_dict() if not ind.empty and "nivel_internacional" in ind.columns else {}

    return {
        "timestamp":               datetime.utcnow().isoformat(),
        "total_funcionarios":      int(sc["cuit"].nunique()) if "cuit" in sc.columns else len(sc),
        "distribucion_riesgo_f3":  dist_f3,
        "distribucion_internacional": dist_int,
        "alertas_conflicto":       len(c1),
        "alertas_puertas":         len(c2),
        "anomalias_ml":            len(ml),
        "indicadores_calculados":  len(ind) > 0,
    }


# ── Scoring Fase 3 — TODOS los registros ─────────────────────────────────

@app.get("/frescura.js", include_in_schema=False)
def frescura_js():
    return FileResponse(FRONT_DIR / "frescura.js", media_type="application/javascript")


@app.get("/i18n.js", include_in_schema=False)
def i18n_js():
    return FileResponse(FRONT_DIR / "i18n.js", media_type="application/javascript")


@app.get("/api/frescura")
def frescura():
    """Ficha de frescura (formato común del ecosistema, ver frescura.py): de
    dónde sale cada dato, qué período cubre, cuándo se cargó y si está atrasado."""
    import re
    from frescura import evaluar

    # El ejercicio vigente y su fecha de consolidación están en la URL que descarga el ETL
    etl = (BASE_DIR / "scripts" / "fase1_etl.py").read_text(encoding="utf-8")
    m = re.search(r"declaraciones-juradas-(\d{4})-consolidado-al-(\d{4})(\d{2})(\d{2})", etl)
    ejercicio, consolidado = (m.group(1), f"{m.group(2)}-{m.group(3)}-{m.group(4)}") if m else (None, None)
    consulta = None
    p = PROC_DIR / "constancias_arca_publico.csv"
    if p.exists():
        fechas = pd.read_csv(p, usecols=["arca_fecha_consulta"], dtype=str)["arca_fecha_consulta"].dropna()
        consulta = fechas.max() if len(fechas) else None

    # "ultima_carga" (reloj TÉCNICO: ¿corrió el proceso?) NO puede salir de
    # max(arca_fecha_consulta): con ~53.000 CUIT, 8.000 por corrida y
    # REFRESH_DIAS=15 en run_constancias.py, el padrón completo se barre en
    # ~7 días y después quedan ~8 días en los que el job corre bien pero no
    # tiene ningún CUIT nuevo para consultar (todo "cache_vigente"). En esos
    # días max(arca_fecha_consulta) queda congelado y, si se lo usara acá,
    # "constancias" aparecía como atrasado_tecnico aunque el proceso nunca
    # falló. run_constancias.py ahora escribe constancias_ultima_ejecucion.txt
    # cada vez que termina una corrida sana (con o sin CUITs nuevos), y eso es
    # lo que mide si el job efectivamente se está ejecutando.
    ultima_carga = None
    p_ejec = PROC_DIR / "constancias_ultima_ejecucion.txt"
    if p_ejec.exists():
        ultima_carga = p_ejec.read_text(encoding="utf-8").strip() or None

    return evaluar("decla", [
        {"id": "ddjj", "dato": "Declaraciones juradas", "fuente": "Oficina Anticorrupción (datos.jus.gob.ar)",
         "periodo": f"ejercicio {ejercicio}, consolidado al {consolidado}" if ejercicio else "sin dato",
         "periodo_fin": consolidado, "ultima_carga": None,
         "frecuencia": "la fuente publica por ejercicio", "max_dias_periodo": 545},
        {"id": "constancias", "dato": "Constancias de inscripción", "fuente": "ARCA",
         "periodo": f"consultadas hasta {consulta}" if consulta else "sin dato",
         "ultima_carga": ultima_carga, "frecuencia": "diaria", "max_dias_carga": 3},
    ])


@app.get("/api/scoring")
def scoring(
    limite:    int           = Query(1000, ge=1, le=5000),
    offset:    int           = Query(0, ge=0),
    nivel:     Optional[str] = Query(None),
    organismo: Optional[str] = Query(None),
):
    """Ranking por riesgo, de a páginas: `total` es la cantidad que cumple los filtros."""
    df = _csv("scoring_riesgo.csv")
    if df.empty:
        raise HTTPException(404, "Sin datos. Corré el pipeline.")
    if nivel and "nivel_riesgo" in df.columns:
        df = df[df["nivel_riesgo"] == nivel.upper()]
    if organismo and "organismo" in df.columns:
        df = df[df["organismo"].str.contains(organismo, case=False, na=False)]
    pagina = df.sort_values("score_riesgo", ascending=False).iloc[offset:offset + limite]
    return {"total": len(df), "limite": limite, "offset": offset, "datos": _rec(pagina)}


# ── Por poder del Estado ──────────────────────────────────────────────────

@app.get("/api/poder/{poder}")
def por_poder(
    poder: str,
    limite:    int           = Query(70000, ge=1, le=70000),
    organismo: Optional[str] = Query(None),
    nivel:     Optional[str] = Query(None),
    buscar:    Optional[str] = Query(None),
):
    df = _csv("scoring_riesgo.csv")
    if df.empty:
        raise HTTPException(404, "Sin datos.")

    p = poder.upper()
    if p not in ("EJECUTIVO", "LEGISLATIVO", "JUDICIAL"):
        raise HTTPException(400, "Poder inválido. Usar: EJECUTIVO, LEGISLATIVO, JUDICIAL")

    df = df[_mask_poder(df, p)]

    if organismo:
        df = df[df["organismo"].str.contains(organismo, case=False, na=False)]
    if nivel:
        df = df[df["nivel_riesgo"] == nivel.upper()]
    if buscar:
        mask_b = (
            df["funcionario_apellido_nombre"].str.contains(buscar, case=False, na=False) |
            df["organismo"].str.contains(buscar, case=False, na=False)
        )
        df = df[mask_b]

    df = df.sort_values("score_riesgo", ascending=False).head(limite)

    organismos = sorted(df["organismo"].dropna().unique().tolist()) if "organismo" in df.columns else []

    return {
        "total":      len(df),
        "poder":      p,
        "organismos": organismos[:100],
        "datos":      _rec_compact(df, _POR_PODER_COLS),
    }


# ── Histórico por CUIT (2022-2023-2024) ──────────────────────────────────

@app.get("/api/historico/{cuit}")
def historico_funcionario(cuit: str):
    cuit_limpio = cuit.replace("-", "").replace(".0", "").strip()
    resultado = {}
    nombres = {
        "2022": "ddjj_2022_norm.csv",
        "2023": "ddjj_2023_norm.csv",
        "2024": "ddjj_normalizada.csv",
    }

    for anio, fname in nombres.items():
        df = _csv(fname)
        # ddjj_normalizada.csv no se sube al repo (sólo existe dentro del
        # pipeline): en producción este endpoint daba 404 para todos. El
        # scoring sí se publica y trae una DDJJ por persona con pn_actual.
        if df.empty and anio == "2024":
            df = _csv("scoring_riesgo.csv")
        if df.empty:
            continue
        cuil_col = _col(df, ["cuit", "cuil", "cuil_declarante"])
        if not cuil_col:
            continue
        # Normalizar CUIT: manejar notación científica (2.017256e+10), guiones, .0
        def norm_cuit(v):
            s = str(v).strip().replace("-", "")
            if 'e+' in s.lower() or 'e-' in s.lower():
                try: s = str(int(float(s)))
                except: return ""
            return s.replace(".0", "").strip()
        serie = df[cuil_col].apply(norm_cuit)
        mask = serie == cuit_limpio
        filas = df[mask]
        if filas.empty:
            continue
        if "tipo_declaracion_jurada_id" in filas.columns:
            anuales = filas[filas["tipo_declaracion_jurada_id"].astype(str).isin(["1","1.0"])]
            fila = anuales.iloc[0] if not anuales.empty else filas.iloc[0]
        else:
            fila = filas.iloc[0]
        resultado[anio] = json.loads(fila.to_json(force_ascii=False))

    if not resultado:
        raise HTTPException(404, f"CUIT {cuit} no encontrado en ningún año.")

    evolucion = {}
    from scripts.tipo_cambio import tc_por_anio
    TC_POR_AÑO = {str(a): v for a, v in tc_por_anio().items()}

    from scripts.utils_oa import parsear_oa

    for anio, row in resultado.items():
        tc = TC_POR_AÑO.get(str(anio), TC_POR_AÑO[max(TC_POR_AÑO)])

        # Patrimonio NETO = bienes − deudas al cierre (antes se informaba como
        # "pn_usd" el total de bienes brutos, sin descontar deudas).
        bienes_ars = parsear_oa(row.get("total_bienes_final") or row.get("total_bienes_inicio"))
        deudas_ars = parsear_oa(row.get("total_deudas_final")) or 0.0
        bienes_usd = round(bienes_ars / tc, 2) if bienes_ars is not None else None
        if row.get("pn_actual") is not None and "total_deudas_final" not in row:
            pn_usd = row.get("pn_actual")          # viene del scoring (mismo cálculo)
        else:
            pn_usd = round((bienes_ars - deudas_ars) / tc, 2) if bienes_ars is not None else row.get("pn_actual")

        ing_ars = parsear_oa(
            row.get("total_ingreso_neto_c1234") or
            row.get("ingresos_neto_gastos") or
            row.get("ingresos_trabajos_alquileres_rentas") or
            row.get("ingresos")
        )
        ing_usd = round(ing_ars / tc, 2) if ing_ars else None

        evolucion[anio] = {
            "pn_usd":    pn_usd,
            "bienes_usd": bienes_usd,
            "ing_usd":   ing_usd,
            "tc_usado":  tc,
        }

    return {
        "cuit":      cuit,
        "evolucion": evolucion,
        "anos":      resultado,
    }


# ── Alertas Fase 2 ────────────────────────────────────────────────────────

@app.get("/api/alertas")
def alertas(tipo: Optional[str] = Query(None)):
    c1 = _csv("alertas_conflicto.csv")
    c2 = _csv("alertas_puertas_giratorias.csv")
    if tipo and tipo.upper() == "CONFLICTO":
        return {"total": len(c1), "datos": _rec(c1)}
    if tipo and tipo.upper() == "PUERTAS":
        return {"total": len(c2), "datos": _rec(c2)}
    todas = pd.concat([c1, c2], ignore_index=True)
    return {"total": len(todas), "datos": _rec(todas)}


# ── Perfil funcionario ────────────────────────────────────────────────────

@app.get("/api/funcionario/{cuil}")
def perfil_funcionario(cuil: str):
    sc = _csv("perfil_riesgo_completo.csv")
    if sc.empty:
        sc = _csv("scoring_riesgo.csv")
    if sc.empty:
        raise HTTPException(404, "Sin datos")

    cuil_col = _col(sc, ["cuit", "cuil", "cuil_declarante"])
    if not cuil_col:
        raise HTTPException(404, "Sin columna CUIL/CUIT")

    cuil_limpio = cuil.replace("-", "").replace(".0", "").strip()
    mask = sc[cuil_col].astype(str).str.replace("-", "").str.replace(".0", "").str.strip() == cuil_limpio
    if not mask.any():
        raise HTTPException(404, f"Funcionario {cuil} no encontrado")

    row = _rec(sc[mask])[0]

    alertas_func = []
    for fname in ["alertas_conflicto.csv", "alertas_puertas_giratorias.csv"]:
        df_al = _csv(fname)
        if df_al.empty: continue
        c_al = _col(df_al, ["cuil_funcionario"])
        if c_al:
            sub = df_al[df_al[c_al].astype(str).str.replace("-","") == cuil.replace("-","")]
            alertas_func.extend(_rec(sub))

    return {"perfil": row, "alertas": alertas_func}


# ── Constancias ARCA / Régimen Simplificado (Inocencia Fiscal) ──────────────

@app.get("/api/constancias/{cuit}")
def constancia_cuit(cuit: str):
    """
    Devuelve el estado de constancia ARCA (A13) y dos indicadores
    relacionados al Régimen Simplificado de Ganancias (Ley 27.799 /
    RG 5820/2026) para un CUIT dado:

      - cumple_topes_regimen_simplificado: SI / NO / SIN_DATOS
            Basado únicamente en topes de ingresos y patrimonio.
            Dato real, disponible para la mayoría de los registros.

      - elegible_regimen_simplificado: SI / NO / SIN_DATOS
            Topes + condición de Gran Contribuyente Nacional (GCN).
            El padrón GCN todavía no está integrado, por lo que este
            campo va a devolver mayormente SIN_DATOS hasta que se
            resuelva (ver scripts/regimen_simplificado.py).

    IMPORTANTE: ninguno de estos dos campos implica adhesión efectiva
    al régimen — eso requiere verificar la caracterización 618 en ARCA
    (ws_sr_constancia_inscripcion), que tampoco está integrado todavía.

    Fuentes:
      - data/processed/constancias_arca.csv
      - data/processed/elegibilidad_regimen_simplificado.csv
    """
    cuit_limpio = _norm_cuit(cuit)
    if not cuit_limpio:
        raise HTTPException(400, f"CUIT inválido: {cuit}")

    resultado = {
        "cuit": cuit_limpio,
        "arca_estado_cuit": None,
        "arca_nombre": None,
        "arca_apellido": None,
        "arca_razon_social": None,
        "arca_actividad_ppal": None,
        "arca_provincia": None,
        "arca_fecha_consulta": None,
        "cumple_topes_regimen_simplificado": "SIN_DATOS",  # SI / NO / SIN_DATOS
        "elegible_regimen_simplificado":     "SIN_DATOS",  # SI / NO / SIN_DATOS
    }

    encontrado = False

    # 1) Constancia ARCA (padrón A13)
    # El repo publica sólo constancias_arca_publico.csv (sin datos personales);
    # el completo existe únicamente en un entorno local.
    df_const = _csv("constancias_arca_publico.csv")
    if df_const.empty:
        df_const = _csv("constancias_arca.csv")
    if not df_const.empty:
        c_cuit = _col(df_const, ["cuit", "cuil"])
        if c_cuit:
            mask = df_const[c_cuit].apply(_norm_cuit) == cuit_limpio
            if mask.any():
                fila = df_const[mask].iloc[0]
                for campo in [
                    "arca_estado_cuit", "arca_nombre", "arca_apellido",
                    "arca_razon_social", "arca_actividad_ppal",
                    "arca_provincia", "arca_fecha_consulta",
                ]:
                    if campo in fila and pd.notna(fila[campo]):
                        resultado[campo] = fila[campo]
                encontrado = True

    # 2) Topes económicos + elegibilidad al Régimen Simplificado
    df_eleg = _csv("elegibilidad_regimen_simplificado.csv")
    if not df_eleg.empty:
        c_cuit = _col(df_eleg, ["cuit", "cuil"])
        if c_cuit:
            mask = df_eleg[c_cuit].apply(_norm_cuit) == cuit_limpio
            if mask.any():
                fila = df_eleg[mask].iloc[0]
                for campo_csv, campo_api in [
                    ("cumple_topes_economicos",       "cumple_topes_regimen_simplificado"),
                    ("elegible_regimen_simplificado", "elegible_regimen_simplificado"),
                ]:
                    if campo_csv in fila:
                        valor = fila.get(campo_csv)
                        if pd.notna(valor) and valor in ("SI", "NO", "SIN_DATOS"):
                            resultado[campo_api] = valor
                encontrado = True

    if not encontrado:
        raise HTTPException(404, f"CUIT {cuit} no encontrado en constancias ni en elegibilidad.")

    return resultado


# ── Judicial ──────────────────────────────────────────────────────────────

@app.get("/api/judicial")
def judicial(
    limite:    int           = Query(2000, ge=1, le=5000),
    provincia: Optional[str] = Query(None),
    cargo:     Optional[str] = Query(None),
    buscar:    Optional[str] = Query(None),
):
    df = _csv("tabla_judicial.csv")
    if df.empty:
        raise HTTPException(404, "Sin datos judiciales. Corré fase 1.")
    if provincia:
        df = df[df["provincia"].str.contains(provincia, case=False, na=False)]
    if cargo:
        df = df[df["cargo"].str.contains(cargo, case=False, na=False)]
    if buscar:
        df = df[
            df["nombre"].str.contains(buscar, case=False, na=False) |
            df["organismo"].str.contains(buscar, case=False, na=False)
        ]
    provincias = sorted(df["provincia"].dropna().unique().tolist()) if "provincia" in df.columns else []
    return {"total": len(df), "provincias": provincias, "datos": _rec(df.head(limite))}


# ── Red de pasos público-privado ─────────

@app.get("/api/red-pasos")
def red_pasos():
    """Declaraciones por organismo y sector privado, sin personas ni empleadores."""
    return armar_red(_csv("alertas_puertas_giratorias.csv"))


# ── Grafo / ML ────────────────────────────────────────────────────────────

@app.get("/api/grafo")
def grafo():
    p = PROC_DIR / "red_societaria.json"
    if not p.exists():
        raise HTTPException(404, "Grafo no generado.")
    return JSONResponse(content=json.loads(p.read_text(encoding="utf-8")))


@app.get("/api/anomalias")
def anomalias():
    df = _csv("anomalias_ml.csv")
    if df.empty:
        raise HTTPException(404, "Sin anomalías.")
    return {"total": len(df), "datos": _rec(df)}


@app.get("/api/clusters")
def clusters():
    df = _csv("clusters_riesgo.csv")
    if df.empty:
        raise HTTPException(404, "Sin clusters.")
    return {"total": len(df), "datos": _rec(df)}


# ── Indicadores Internacionales ───────────────────────────────────────────

@app.get("/api/indicadores/resumen")
def indicadores_resumen():
    df = _csv("indicadores_internacionales.csv")
    if df.empty:
        raise HTTPException(404, "Sin indicadores.")
    from scripts.indicadores_internacionales import resumen_json
    return resumen_json(df)


@app.get("/api/indicadores/ranking")
def indicadores_ranking(
    limite:    int           = Query(50, ge=1, le=500),
    nivel:     Optional[str] = Query(None),
    marco:     Optional[str] = Query(None),
    organismo: Optional[str] = Query(None),
):
    df = _csv("indicadores_internacionales.csv")
    if df.empty:
        raise HTTPException(404, "Sin indicadores")
    if nivel:
        df = df[df["nivel_internacional"].eq(nivel.upper())]
    if organismo and "organismo" in df.columns:
        df = df[df["organismo"].str.contains(organismo, case=False, na=False)]
    col_ord = f"score_{marco.lower()}" if marco and f"score_{marco.lower()}" in df.columns else "score_internacional"
    df = df.sort_values(col_ord, ascending=False).head(limite)
    return {"total": len(df), "ordenado_por": col_ord, "datos": _rec(df)}


@app.get("/api/indicadores/funcionario/{cuil}")
def indicadores_funcionario(cuil: str):
    df = _csv("perfil_riesgo_completo.csv")
    if df.empty:
        df = _csv("indicadores_internacionales.csv")
    if df.empty:
        raise HTTPException(404, "Sin datos de indicadores")

    cuil_col = _col(df, ["cuit", "cuil", "cuil_declarante"])
    if not cuil_col:
        raise HTTPException(404, "Sin columna CUIL/CUIT")

    cuil_limpio = cuil.replace("-", "").replace(".0", "").strip()
    mask = df[cuil_col].astype(str).str.replace("-", "").str.replace(".0", "").str.strip() == cuil_limpio
    if not mask.any():
        raise HTTPException(404, f"Funcionario {cuil} no encontrado")

    row = _rec(df[mask])[0]
    breakdown = {
        "FATF":  {"score": row.get("score_fatf",0), "A1_pep": {"score":row.get("A1_pep",0),"bandera":row.get("A1_pep_bandera","VERDE")}, "A2_beneficial_ow": {"score":row.get("A2_beneficial_ow",0),"bandera":row.get("A2_beneficial_ow_bandera","VERDE")}, "A3_cash_ratio": {"score":row.get("A3_cash_ratio",0),"bandera":row.get("A3_cash_ratio_bandera","VERDE")}, "A4_jurisdiccion": {"score":row.get("A4_jurisdiccion",0),"bandera":row.get("A4_jurisdiccion_bandera","VERDE")}},
        "World_Bank": {"score": row.get("score_wb",0), "B1_pares_lac": {"score":row.get("B1_pares_lac",0),"bandera":row.get("B1_pares_lac_bandera","VERDE")}, "B2_brecha_sal": {"score":row.get("B2_brecha_sal",0),"bandera":row.get("B2_brecha_sal_bandera","VERDE")}},
        "TI":    {"score": row.get("score_ti",0), "C1_velocidad": {"score":row.get("C1_velocidad",0),"bandera":row.get("C1_velocidad_bandera","VERDE")}, "C2_sector": {"score":row.get("C2_sector",0),"bandera":row.get("C2_sector_bandera","VERDE")}},
        "OCDE":  {"score": row.get("score_ocde",0), "D1_completitud": {"score":row.get("D1_completitud",0),"bandera":row.get("D1_completitud_bandera","VERDE")}, "D2_conflicto": {"score":row.get("D2_conflicto",0),"bandera":row.get("D2_conflicto_bandera","VERDE")}, "D3_puerta": {"score":row.get("D3_puerta",0),"bandera":row.get("D3_puerta_bandera","VERDE")}, "D4_evolucion": {"score":row.get("D4_evolucion",0),"bandera":row.get("D4_evolucion_bandera","VERDE")}},
    }
    return {"perfil": row, "breakdown_por_marco": breakdown, "score_internacional": row.get("score_internacional",0), "nivel_internacional": row.get("nivel_internacional","BAJO")}


@app.get("/api/indicadores/contexto-lac")
def contexto_lac():
    return {
        # CPI 2025 (Transparency International, feb-2026): Argentina 36; promedio Américas 42;
        # mejor de América Latina Uruguay 73; peor Venezuela 10.
        "argentina": {"cpi_ti":36,"cpi_ti_anio":2025,"wb_cci_percentil":43.8,"fatf_estado":"No integra la lista gris del GAFI (salió en 2014)","ocde_miembro":False,"ocde_adherente_pac":True},
        "referencia_lac": {"cpi_promedio_americas":42,"wb_cci_percentil_lac":49.3,"mejor_cpi_lac":{"pais":"Uruguay","cpi":73},"peor_cpi_lac":{"pais":"Venezuela","cpi":10}},
        "fuentes": {"FATF":"https://www.fatf-gafi.org","WB":"https://www.worldbank.org/en/publication/worldwide-governance-indicators","TI":"https://www.transparency.org/en/cpi/2025","OCDE":"https://www.oecd.org/gov/ethics/"},
    }


# ── Run pipeline ──────────────────────────────────────────────────────────

@app.post("/api/run-pipeline")
def run_pipeline_endpoint(
    fases: list[int] = [1, 2, 3, 4],
    x_pipeline_token: Optional[str] = Header(None),
):
    # Sin PIPELINE_TOKEN configurado en Railway el endpoint queda deshabilitado
    # (antes aceptaba la clave por defecto "dev-token": cualquiera podía lanzar
    # el pipeline completo y dejar la API ocupada hasta 10 minutos).
    import hmac
    token = os.getenv("PIPELINE_TOKEN", "")
    if not token:
        raise HTTPException(503, "Endpoint deshabilitado: falta PIPELINE_TOKEN")
    if not x_pipeline_token or not hmac.compare_digest(x_pipeline_token, token):
        raise HTTPException(401, "Token inválido")
    import subprocess, sys
    cmd = [sys.executable, str(BASE_DIR / "pipeline.py"), "--fase"] + [str(f) for f in fases]
    # Popen no acepta capture_output (daba TypeError → 500 siempre)
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR), timeout=600)
    stdout, stderr = proc.stdout, proc.stderr
    return {"status": "ok" if proc.returncode == 0 else "error", "returncode": proc.returncode, "stdout": stdout[-3000:], "stderr": stderr[-1000:] if stderr else None}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)), reload=True)