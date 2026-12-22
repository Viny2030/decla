"""Direcciones que dejaron de existir (comprobadas el 22/12/2026) no vuelven a las páginas."""
from pathlib import Path

PAGINAS = list((Path(__file__).parent.parent / "frontend").rglob("*.html"))
MUERTAS = [
    "datos.gob.ar/dataset/justicia-declaraciones-juradas-patrimoniales-integrales-caracter-publico",
    "ipu.org/resources/publications/reports/2023-10/world-e-parliament-report-2023",
    "diputados.gov.ar/diputados/nomina.html",
    "hcdn.gob.ar/secdir/sil/",
    "constitucion_nacional_argentina_0.pdf",
    'href="https://api.argentinadatos.com/v1/senado"',
]


def test_sin_enlaces_muertos():
    assert PAGINAS
    for p in PAGINAS:
        texto = p.read_text(encoding="utf-8")
        assert not [u for u in MUERTAS if u in texto], p.name
