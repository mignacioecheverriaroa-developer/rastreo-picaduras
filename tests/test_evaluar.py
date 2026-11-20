import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))

import evaluar  # noqa: E402
from tests.conftest import jpeg  # noqa: E402


def test_evaluacion_simulada_genera_informe_y_detecta_subestimados(tmp_path):
    for clase in ("arana_rincon", "mosquito"):
        (tmp_path / "fotos" / clase).mkdir(parents=True)
        (tmp_path / "fotos" / clase / "a.jpg").write_bytes(jpeg())
    (tmp_path / "fotos" / "carpeta_rara").mkdir()
    (tmp_path / "fotos" / "mosquito" / "a.json").write_text('{"tiempo_desde": "1_6h", "zona": "pierna_pie", "edad": "5_17"}')

    salida = tmp_path / "informe"
    assert evaluar.main([str(tmp_path / "fotos"), "--simulado", "--salida", str(salida)]) == 0
    texto = (salida / "informe.md").read_text()
    # Con síntomas neutros y una IA que no ve nada, la araña de rincón queda en "consulta 24 h": debe marcarse
    assert "subestimadas (urgencia final bajo 'urgencia'): 1**" in texto
    assert "SIMULADO" in texto
    assert (salida / "resultados.csv").read_text().count("\n") == 3


def test_sin_fotos_devuelve_error(tmp_path):
    assert evaluar.main([str(tmp_path), "--simulado"]) == 1
