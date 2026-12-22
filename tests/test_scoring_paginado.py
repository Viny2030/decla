"""/api/scoring entrega el ranking de a páginas y no las 70.000 filas (51 MB) de una vez."""
import pandas as pd
from fastapi.testclient import TestClient

import api.main as m


def pedir(consulta=""):
    original = m._csv
    m._csv = lambda nombre: pd.DataFrame({"score_riesgo": range(2500), "nivel_riesgo": "BAJO"})
    try:
        return TestClient(m.app).get("/api/scoring" + consulta)
    finally:
        m._csv = original


def test_por_defecto_devuelve_mil_y_dice_el_total():
    r = pedir().json()
    assert len(r["datos"]) == 1000 and r["total"] == 2500 and r["offset"] == 0
    assert r["datos"][0]["score_riesgo"] == 2499


def test_offset_trae_la_pagina_siguiente():
    r = pedir("?offset=2000").json()
    assert len(r["datos"]) == 500 and r["datos"][0]["score_riesgo"] == 499


def test_no_se_puede_pedir_todo_de_una():
    assert pedir("?limite=70000").status_code == 422
