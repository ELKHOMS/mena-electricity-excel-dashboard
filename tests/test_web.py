"""The web dashboard computes the same numbers as the Excel formulas.

web/calc.js is run with Node (skipped if Node is missing) and compared with the
values Excel/LibreOffice cached in the workbook, and with pandas for other picks.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed to run web/calc.js")


def run_calc(picks):
    script = """
const calc = require(process.argv[1]); const fs = require('fs');
const rows = calc.parseCsv(fs.readFileSync(process.argv[2], 'utf8'));
const picks = JSON.parse(process.argv[3]);
console.log(JSON.stringify(picks.map(([c, y, p]) => calc.dashboard(rows, c, y, p))));
"""
    out = subprocess.run([NODE, "-e", script, str(ROOT / "web" / "calc.js"),
                          str(ROOT / "data" / "mena_electricity_2000_2024.csv"), json.dumps(picks)],
                         check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def test_matches_the_workbook_cached_values():
    ws = load_workbook(ROOT / "MENA_Electricity_Dashboard.xlsx", data_only=True)["Dashboard"]
    country, year, compare = ws["C5"].value, int(ws["C6"].value), int(ws["C7"].value)
    d = run_calc([[country, year, compare]])[0]
    k = d["kpis"]
    expected = {"generation": "B10", "cagr": "C10", "renewables_share": "D10", "solar_wind_share": "E10",
                "gas_share": "F10", "kwh_per_person": "G10", "renewables_rank": "H10"}
    for key, cell in expected.items():
        assert k[key] == pytest.approx(ws[cell].value, rel=1e-9, abs=1e-9), key
    for i, m in enumerate(d["mix"]):
        assert m["twh"] == pytest.approx(ws[f"K{7 + i}"].value)
        assert m["share"] == pytest.approx(ws[f"L{7 + i}"].value)
        assert m["change"] == pytest.approx(ws[f"M{7 + i}"].value)


@pytest.mark.parametrize("pick", [["Morocco", 2020, 2005], ["Saudi Arabia", 2024, 2000], ["Jordan", 2015, 2010]])
def test_matches_pandas_for_other_picks(pick):
    df = pd.read_csv(ROOT / "data" / "mena_electricity_2000_2024.csv")
    src = ["gas_twh", "oil_twh", "coal_twh", "nuclear_twh", "hydro_twh", "solar_twh", "wind_twh", "other_ren_twh"]
    df["gen"] = df[src].sum(axis=1)
    df["ren"] = df[["hydro_twh", "solar_twh", "wind_twh", "other_ren_twh"]].sum(axis=1)
    df["share"] = df["ren"] / df["gen"]
    country, year, compare = pick
    r = df[(df.country == country) & (df.year == year)].iloc[0]
    c = df[(df.country == country) & (df.year == compare)].iloc[0]
    k = run_calc([pick])[0]["kpis"]
    assert k["generation"] == pytest.approx(r.gen)
    assert k["cagr"] == pytest.approx((r.gen / c.gen) ** (1 / (year - compare)) - 1)
    assert k["renewables_share"] == pytest.approx(r.share)
    assert k["kwh_per_person"] == pytest.approx(r.gen * 1e9 / r.population)
    same = df[df.year == year]
    assert k["renewables_rank"] == 1 + int((same.share > r.share).sum())
