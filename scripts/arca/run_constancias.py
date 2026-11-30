"""
run_constancias.py
Consulta el Padrón A13 de ARCA para los funcionarios en
data/processed/sujetos_obligados_clean.csv y guarda el resultado
en data/processed/constancias_arca.csv

Dedup + exclusión (evita reconsultar todo en cada corrida):
  - CUITs nuevos (no en constancias_arca.csv): siempre se consultan.
  - CUITs en cache SIN error: se reconsultan solo si pasaron
    >= REFRESH_DIAS días desde arca_fecha_consulta.
  - CUITs en cache CON error: se reintentan hasta MAX_INTENTOS_ERROR
    veces (contador acumulado en arca_intentos_error); luego se excluyen.

Columnas clave en la salida:
    cuit
    arca_nombre
    arca_apellido
    arca_razon_social
    arca_estado_cuit        ACTIVO / INACTIVO
    arca_tipo_persona       FISICA / JURIDICA
    arca_actividad_ppal
    arca_domicilio_fiscal
    arca_provincia
    arca_fecha_nacimiento
    arca_error
    arca_intentos_error     contador de errores consecutivos
    arca_fecha_consulta
"""

import os
import re
import sys
import time
import logging
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from scripts.arca.padron_a13 import PadronA13
from scripts.arca.wsaa import ArcaCredencialesError, verificar_credenciales

logging.basicConfig(level=logging.INFO, format="[ARCA] %(message)s")
log = logging.getLogger(__name__)

BASE_DIR  = Path(__file__).resolve().parent.parent.parent
PROC_DIR  = BASE_DIR / "data" / "processed"
INPUT_CSV = PROC_DIR / "sujetos_obligados_clean.csv"
OUT_CSV   = PROC_DIR / "constancias_arca.csv"          # completo: NO se sube al repo (domicilio, fecha de nacimiento)
PUBLICO_CSV = PROC_DIR / "constancias_arca_publico.csv"  # subconjunto sin datos personales: es el que se publica
MARCA_EJECUCION = PROC_DIR / "constancias_ultima_ejecucion.txt"  # fecha de la última corrida SANA
                                                                   # (con o sin CUITs nuevos). /api/frescura la
                                                                   # usa para "ultima_carga" en vez de
                                                                   # max(arca_fecha_consulta): ese máximo queda
                                                                   # congelado durante los días de REFRESH_DIAS
                                                                   # en los que el job corre bien pero no tiene
                                                                   # nada nuevo para consultar, y eso generaba
                                                                   # falsos positivos de "atrasado_tecnico".

# Columnas que se publican (lo mismo que ya devuelve /api/constancias/{cuit},
# sin domicilio fiscal ni fecha de nacimiento)
COLS_PUBLICAS = ["cuit", "arca_estado_cuit", "arca_tipo_persona", "arca_actividad_ppal",
                 "arca_provincia", "arca_fecha_consulta"]

# Tope por corrida: con ~53.000 CUIT y 0,3 s de pausa, una consulta completa
# supera el límite de 6 h de GitHub Actions y, como sólo se guardaba al final,
# no quedaba nada. Con tope + caché de Actions avanza por tandas.
MAX_POR_CORRIDA = int(os.getenv("ARCA_MAX_POR_CORRIDA", "8000"))

PAUSA = 0.3  # segundos entre consultas

REFRESH_DIAS       = 15  # re-consultar CUITs OK después de N días
MAX_INTENTOS_ERROR = 3   # reintentar CUITs con error hasta N veces, luego excluir
MAX_ERRORES_SEGUIDOS = int(os.getenv("ARCA_MAX_ERRORES_SEGUIDOS", "25"))  # corta la corrida

# Errores de configuración / infraestructura (certificado, WSAA, red): no son
# culpa del CUIT y no deben consumir sus reintentos. Hasta oct-2026 el secret
# ARCA_CERT era ilegible y las 8.000 consultas diarias fallaban con
# "Unable to load signer certificate", lo que iba excluyendo a todo el padrón.
_RE_ERROR_INFRA = re.compile(
    r"openssl|signer certificate|WSAA|PEM|ARCA_CERT|ARCA_KEY|Connection|Timeout|timed out|"
    r"Max retries|NameResolution|A13 error 5\d\d", re.IGNORECASE)


def _es_error_infra(msg) -> bool:
    return bool(msg) and not (isinstance(msg, float) and pd.isna(msg)) and bool(_RE_ERROR_INFRA.search(str(msg)))


def _norm_cuit(v) -> str:
    """Normaliza CUIT a string de solo dígitos (sin guiones, sin '.0')."""
    if pd.isna(v):
        return ""
    s = str(v).strip().replace("-", "")
    if s.endswith(".0"):
        s = s[:-2]
    return s


def procesar_resultado(data: dict, cuit_original: str) -> dict:
    """Extrae campos relevantes de la respuesta get_persona del A13."""
    row = {
        "cuit":                 cuit_original,
        "arca_nombre":          data.get("nombre"),
        "arca_apellido":        data.get("apellido"),
        "arca_razon_social":    data.get("razonSocial"),
        "arca_estado_cuit":     data.get("estadoClave"),
        "arca_tipo_persona":    data.get("tipoPersona"),
        "arca_actividad_ppal":  data.get("descripcionActividadPrincipal"),
        "arca_fecha_nacimiento":data.get("fechaNacimiento", "")[:10] if data.get("fechaNacimiento") else None,
        "arca_domicilio_fiscal": None,
        "arca_provincia":       None,
        "arca_error":           None,
        "arca_intentos_error":  0,
        "arca_fecha_consulta":  datetime.now().strftime("%Y-%m-%d"),
    }

    # Domicilio fiscal
    domicilios = data.get("domicilio", [])
    if isinstance(domicilios, dict):
        domicilios = [domicilios]
    fiscal = next((d for d in domicilios if d.get("tipoDomicilio") == "FISCAL"), None)
    if fiscal:
        row["arca_domicilio_fiscal"] = fiscal.get("direccion")
        row["arca_provincia"]        = fiscal.get("descripcionProvincia")

    return row


def cargar_padron(input_csv: Path) -> list[tuple[str, str]]:
    """
    Lee sujetos_obligados_clean.csv y devuelve una lista de pares
    (cuit_original, cuit_norm), deduplicada por cuit_norm (se queda
    con el primer formato de 'cuit_original' encontrado).
    """
    df = pd.read_csv(input_csv, low_memory=False)
    log.info(f"Filas en {input_csv.name}: {len(df)}")

    col_cuit = next((c for c in df.columns if "cuit" in c.lower() or "cuil" in c.lower()), None)
    if not col_cuit:
        log.error("No se encontró columna CUIT/CUIL en el CSV")
        sys.exit(1)
    log.info(f"Columna CUIT: {col_cuit}")

    vistos: dict[str, str] = {}
    for original in df[col_cuit]:
        norm = _norm_cuit(original)
        if norm and norm not in vistos:
            vistos[norm] = str(original)

    pares = list(vistos.items())  # [(cuit_norm, cuit_original), ...]
    log.info(f"CUITs únicos en padrón: {len(pares)}")
    return [(orig, norm) for norm, orig in pares]


def cargar_cache(out_csv: Path) -> pd.DataFrame:
    if not out_csv.exists():
        return pd.DataFrame()
    cache = pd.read_csv(out_csv, low_memory=False, dtype={"cuit": str})
    if cache.empty:
        return cache
    cache["_cuit_norm"] = cache["cuit"].apply(_norm_cuit)
    if "arca_intentos_error" not in cache.columns:
        cache["arca_intentos_error"] = 0
    cache["arca_intentos_error"] = pd.to_numeric(
        cache["arca_intentos_error"], errors="coerce"
    ).fillna(0).astype(int)
    return cache


def clasificar(padron: list[tuple[str, str]], cache: pd.DataFrame) -> dict:
    """
    Clasifica cada (cuit_original, cuit_norm) del padrón en:
      'nuevos'           — no estaban en cache
      'refresh'          — en cache OK pero vencidos (>= REFRESH_DIAS)
      'retry_error'      — en cache con error y aún con reintentos disponibles
      'cache_vigente'    — en cache OK y dentro de la ventana de refresh (no tocar)
      'excluidos_error'  — en cache con error y reintentos agotados
    Devuelve dict con listas de (cuit_original, cuit_norm).
    """
    resultado = {
        "nuevos": [], "refresh": [], "retry_error": [],
        "cache_vigente": [], "excluidos_error": [],
    }

    if cache.empty:
        resultado["nuevos"] = padron
        return resultado

    cache_idx = cache.set_index("_cuit_norm")
    hoy = datetime.now()

    for original, norm in padron:
        if norm not in cache_idx.index:
            resultado["nuevos"].append((original, norm))
            continue

        fila = cache_idx.loc[norm]
        if isinstance(fila, pd.DataFrame):  # por si hay duplicados en el cache
            fila = fila.iloc[0]

        error = fila.get("arca_error")
        tiene_error = pd.notna(error) and str(error).strip() != ""

        if tiene_error and _es_error_infra(error):
            resultado["nuevos"].append((original, norm))
            continue

        if tiene_error:
            intentos = int(fila.get("arca_intentos_error", 0))
            if intentos < MAX_INTENTOS_ERROR:
                resultado["retry_error"].append((original, norm))
            else:
                resultado["excluidos_error"].append((original, norm))
            continue

        # Sin error: chequear frescura
        fecha_str = fila.get("arca_fecha_consulta")
        try:
            fecha = datetime.strptime(str(fecha_str), "%Y-%m-%d")
            vencido = (hoy - fecha) >= timedelta(days=REFRESH_DIAS)
        except (ValueError, TypeError):
            vencido = True  # fecha inválida/faltante -> re-consultar

        if vencido:
            resultado["refresh"].append((original, norm))
        else:
            resultado["cache_vigente"].append((original, norm))

    return resultado


def consultar(cliente: PadronA13, a_consultar: list[tuple[str, str]], cache: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    """Devuelve (resultados, abortada). Si hay MAX_ERRORES_SEGUIDOS errores
    seguidos la corrida se corta y esa racha de errores se descarta (no se
    guarda ni consume reintentos): casi siempre es una caída de ARCA o un
    problema de credenciales, no de los CUIT."""
    resultados = []
    errores = 0
    seguidos = 0
    abortada = False

    for i, (original, norm) in enumerate(a_consultar, 1):
        try:
            data = cliente.get_persona(int(norm))
            row  = procesar_resultado(data, original)
            seguidos = 0
            log.info(f"[{i}/{len(a_consultar)}] {original} → {row['arca_nombre']} {row['arca_apellido']} ({row['arca_estado_cuit']})")
        except Exception as e:
            if "se encuentra INACTIVA" in str(e):
                # Respuesta válida de ARCA (no un error): la clave está inactiva
                row = {"cuit": original, "arca_estado_cuit": "INACTIVO", "arca_error": None,
                       "arca_intentos_error": 0, "arca_fecha_consulta": datetime.now().strftime("%Y-%m-%d")}
                log.info(f"[{i}/{len(a_consultar)}] {original} → (INACTIVO)")
                seguidos = 0
                resultados.append(row)
                time.sleep(PAUSA)
                continue
            log.warning(f"[{i}/{len(a_consultar)}] {original} → ERROR: {e}")
            intentos_previos = 0
            if not cache.empty:
                prev = cache[cache["_cuit_norm"] == norm]
                if not prev.empty:
                    intentos_previos = int(prev.iloc[0].get("arca_intentos_error", 0))
            infra = isinstance(e, ArcaCredencialesError) or _es_error_infra(e)
            row = {
                "cuit":                  original,
                "arca_nombre":           None,
                "arca_apellido":         None,
                "arca_razon_social":     None,
                "arca_estado_cuit":      None,
                "arca_tipo_persona":     None,
                "arca_actividad_ppal":   None,
                "arca_fecha_nacimiento": None,
                "arca_domicilio_fiscal": None,
                "arca_provincia":        None,
                "arca_error":            str(e),
                "arca_intentos_error":   intentos_previos + (0 if infra else 1),
                "arca_fecha_consulta":   datetime.now().strftime("%Y-%m-%d"),
            }
            errores += 1
            seguidos += 1

        resultados.append(row)
        if seguidos >= MAX_ERRORES_SEGUIDOS:
            log.error(f"{seguidos} errores seguidos: se corta la corrida y se descarta esa racha.")
            resultados = resultados[:-seguidos]
            abortada = True
            break
        time.sleep(PAUSA)

    log.info(f"Errores en esta corrida: {errores}  |  Guardados: {len(resultados)}")
    return pd.DataFrame(resultados), abortada


def guardar_publico(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        return
    # Sólo filas con respuesta real de ARCA: una fila con error tiene todos los
    # campos vacíos y la API la devolvía como "encontrada" con nulos.
    ok = df["arca_estado_cuit"].notna() if "arca_estado_cuit" in df.columns else pd.Series(False, index=df.index)
    if "arca_error" in df.columns:
        ok &= df["arca_error"].isna() | (df["arca_error"].astype(str).str.strip() == "")
    pub = df[ok].reindex(columns=COLS_PUBLICAS)
    pub["cuit"] = pub["cuit"].map(_norm_cuit)
    pub = pub.sort_values("cuit", kind="mergesort")
    pub.to_csv(PUBLICO_CSV, index=False)
    log.info(f"Publicable: {PUBLICO_CSV.name} ({len(pub)} filas con datos de ARCA de {len(df)}, "
             f"sin domicilio ni fecha de nacimiento)")


def marcar_ejecucion_ok() -> None:
    """Registra que el proceso completó una corrida sana (con o sin CUITs
    nuevos para consultar). Separado de arca_fecha_consulta a propósito:
    ese campo es la fecha del DATO (cuándo se consultó CADA CUIT) y queda
    congelado durante los días de cache_vigente; esto es la fecha de la
    ÚLTIMA VEZ QUE EL PROCESO CORRIÓ BIEN, que es lo que /api/frescura
    necesita para distinguir "no hay nada nuevo que consultar" de
    "el job está roto"."""
    MARCA_EJECUCION.write_text(datetime.now().strftime("%Y-%m-%d"), encoding="utf-8")


def main():
    if not INPUT_CSV.exists():
        log.error(f"No existe {INPUT_CSV} — corré primero la Fase 1 del pipeline")
        sys.exit(1)

    padron = cargar_padron(INPUT_CSV)
    cache  = cargar_cache(OUT_CSV)

    clasif = clasificar(padron, cache)

    log.info(f"\n{'='*50}")
    log.info(f"  Nuevos             : {len(clasif['nuevos'])}")
    log.info(f"  Refresh (>{REFRESH_DIAS}d)     : {len(clasif['refresh'])}")
    log.info(f"  Retry error        : {len(clasif['retry_error'])}")
    log.info(f"  Cache vigente (skip): {len(clasif['cache_vigente'])}")
    log.info(f"  Excluidos (error x{MAX_INTENTOS_ERROR}+): {len(clasif['excluidos_error'])}")
    log.info(f"{'='*50}")

    a_consultar = (clasif["nuevos"] + clasif["retry_error"] + clasif["refresh"])[:MAX_POR_CORRIDA]

    if not a_consultar:
        log.info("Nada para consultar — constancias_arca.csv ya está al día.")
        guardar_publico(cache.drop(columns=["_cuit_norm"], errors="ignore"))
        marcar_ejecucion_ok()
        return

    prod    = os.getenv("ARCA_PROD", "0") == "1"
    log.info(f"Entorno: {'PRODUCCIÓN' if prod else 'HOMOLOGACIÓN'}")
    if not prod:
        log.warning("ARCA_PROD no es \"1\": se consulta HOMOLOGACIÓN. Un certificado de producción "
                    "no autentica ahí. Definir el secret ARCA_PROD=1.")

    # Verificación previa: si el certificado o la clave no sirven, no tiene
    # sentido hacer 8.000 consultas que fallan igual (y antes se guardaban como
    # error de cada CUIT y se publicaba un archivo vacío).
    try:
        info = verificar_credenciales()
        log.info(f"Certificado OK — {info['subject']} — vence {info['vence']}")
        cliente = PadronA13(prod=prod)
        cliente._get_auth()
        log.info("WSAA OK — ticket obtenido")
    except Exception as e:
        log.error(f"Credenciales ARCA inválidas, no se consulta nada ni se toca la caché: {e}")
        sys.exit(2)

    log.info(f"A consultar esta corrida: {len(a_consultar)}")

    df_nuevos, abortada = consultar(cliente, a_consultar, cache)
    a_consultar = a_consultar[:len(df_nuevos)] if abortada else a_consultar

    # Combinar con cache: descartar filas que se acaban de actualizar,
    # mantener el resto (incluye cache_vigente y excluidos_error tal cual)
    if not cache.empty:
        norms_actualizados = {norm for _, norm in a_consultar}
        cache_restante = cache[~cache["_cuit_norm"].isin(norms_actualizados)].drop(columns=["_cuit_norm"])
        df_out = pd.concat([cache_restante, df_nuevos], ignore_index=True)
    else:
        df_out = df_nuevos

    df_out.to_csv(OUT_CSV, index=False)
    guardar_publico(df_out)
    if abortada:
        log.error("Corrida cortada por errores seguidos (se guardó lo consultado antes del corte).")
        sys.exit(3)

    marcar_ejecucion_ok()

    log.info(f"\n{'='*50}")
    log.info(f"Total en {OUT_CSV.name}: {len(df_out)}")
    if "arca_estado_cuit" in df_out.columns:
        log.info(f"ACTIVOS: {(df_out['arca_estado_cuit'] == 'ACTIVO').sum()}")
    log.info(f"Guardado en: {OUT_CSV}")


if __name__ == "__main__":
    main()