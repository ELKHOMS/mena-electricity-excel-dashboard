"""Build the interactive web version of the dashboard (web/ -> site/) for a free static host."""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site"

if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "web", OUT)
    shutil.copy(ROOT / "data" / "mena_electricity_2000_2024.csv", OUT)
    shutil.copy(ROOT / "data" / "SOURCE-AND-LICENSE.md", OUT)
    shutil.copy(ROOT / "MENA_Electricity_Dashboard.xlsx", OUT)
    print(OUT, sorted(p.name for p in OUT.iterdir()))
