"""The data is consistent, and the workbook is built from formulas wired to the right cells."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_dashboard as B  # noqa: E402

SOURCES = ["gas_twh", "oil_twh", "coal_twh", "nuclear_twh", "hydro_twh", "solar_twh", "wind_twh", "other_ren_twh"]


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(B.SRC)


@pytest.fixture(scope="module")
def wb(tmp_path_factory, df):
    B.OUT = tmp_path_factory.mktemp("x") / "dash.xlsx"
    return load_workbook(B.build())


def test_data_shape(df):
    assert df["country"].nunique() == 12 and df["year"].min() == 2000 and df["year"].max() == 2024
    assert len(df) == 12 * 25 and not df.duplicated(["country", "year"]).any()
    assert (df[SOURCES] >= 0).all().all() and df["population"].gt(0).all()


def test_egypt_2024_figures_from_the_csv(df):
    """Independent pandas figures that the Dashboard formulas must reproduce (checked after a LibreOffice recalc)."""
    e = df[(df.country == "Egypt") & (df.year == 2024)].iloc[0]
    gen = e[SOURCES].sum()
    assert gen == pytest.approx(237.39, abs=0.01)
    assert (e.hydro_twh + e.solar_twh + e.wind_twh + e.other_ren_twh) / gen == pytest.approx(0.112, abs=0.001)
    assert gen * 1e9 / e.population == pytest.approx(2037, abs=1)


def test_dashboard_is_formulas_not_typed_numbers(wb):
    d = wb["Dashboard"]
    for col in "BCDEFGH":
        assert str(d[f"{col}10"].value).startswith("="), col
    for r in range(7, 16):
        assert str(d[f"K{r}"].value).startswith("=")
    assert d["C5"].value == "Egypt" and d["C6"].value == 2024


def test_data_sheet_formula_columns(wb, df):
    ws = wb["Data"]
    assert ws.max_row == len(df) + 1
    assert ws["N2"].value == "=SUM(D2:K2)" and ws["Q2"].value == "=IFERROR(P2/N2,0)"
    assert ws["S2"].value == "=IFERROR(N2*10^9/C2,0)"


def test_inputs_have_dropdowns_and_charts_exist(wb):
    d = wb["Dashboard"]
    cells = {str(c) for dv in d.data_validations.dataValidation for c in dv.sqref.ranges}
    assert {"C5", "C6", "C7"} <= cells
    assert len(d._charts) == 4


def test_no_volatile_or_unsupported_functions(wb):
    banned = ("XLOOKUP", "FILTER(", "SORT(", "UNIQUE(", "INDIRECT(", "OFFSET(")
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    assert not any(b in c.value.upper() for b in banned), (ws.title, c.coordinate)
