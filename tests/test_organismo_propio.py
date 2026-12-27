import pandas as pd

from api import main


def test_el_nombre_del_declarante_no_figura_como_organismo(tmp_path, monkeypatch):
    pd.DataFrame({
        "funcionario_apellido_nombre": ["MOYA ANGEL ROBERTO", "DE LA ROSA MARIA"],
        "organismo": ["ANGEL ROBERTO, MOYA", "AUDITORIA GENERAL DE LA NACION"],
    }).to_csv(tmp_path / "x.csv", index=False)
    monkeypatch.setattr(main, "PROC_DIR", tmp_path)
    df = main._csv("x.csv")
    assert pd.isna(df["organismo"][0])
    assert df["organismo"][1] == "AUDITORIA GENERAL DE LA NACION"
