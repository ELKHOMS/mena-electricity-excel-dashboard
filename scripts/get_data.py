"""Download Our World in Data's energy dataset and keep 12 MENA countries, 2000-2024.

    python scripts/get_data.py            # writes data/mena_electricity_2000_2024.csv

Source: Our World in Data, https://github.com/owid/energy-data (CC BY 4.0).
Electricity figures there come from Ember and the Energy Institute Statistical Review of World Energy.
"""
from pathlib import Path

import pandas as pd

URL = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"
OUT = Path(__file__).resolve().parents[1] / "data" / "mena_electricity_2000_2024.csv"
COUNTRIES = ["Egypt", "Saudi Arabia", "United Arab Emirates", "Iraq", "Algeria", "Kuwait",
             "Qatar", "Oman", "Morocco", "Libya", "Jordan", "Tunisia"]
COLUMNS = {  # OWID column -> our column (all electricity in TWh)
    "gas_electricity": "gas_twh",
    "oil_electricity": "oil_twh",
    "coal_electricity": "coal_twh",
    "nuclear_electricity": "nuclear_twh",
    "hydro_electricity": "hydro_twh",
    "solar_electricity": "solar_twh",
    "wind_electricity": "wind_twh",
    "other_renewable_exc_biofuel_electricity": "other_ren_twh",
    "biofuel_electricity": "bio_twh",
    "electricity_generation": "generation_twh",
    "electricity_demand": "demand_twh",
    "net_elec_imports": "net_imports_twh",
    "population": "population",
}


def build(src: str | Path = URL) -> pd.DataFrame:
    raw = pd.read_csv(src, usecols=["country", "year", *COLUMNS])
    df = raw[raw["country"].isin(COUNTRIES) & raw["year"].between(2000, 2024)].rename(columns=COLUMNS)
    sources = ["gas_twh", "oil_twh", "coal_twh", "nuclear_twh", "hydro_twh", "solar_twh", "wind_twh",
               "other_ren_twh", "bio_twh"]
    # A blank source in OWID means the country reports no generation from it (e.g. no hydro in the Gulf).
    df[sources] = df[sources].fillna(0.0)
    df["other_ren_twh"] = df["other_ren_twh"] + df.pop("bio_twh")
    sources.remove("bio_twh")
    gap = (df[sources].sum(axis=1) - df["generation_twh"]).abs().max()
    if gap > 0.01:
        raise ValueError(f"Sources don't add up to total generation (max gap {gap:.3f} TWh)")
    df = df.drop(columns="generation_twh")  # the workbook recomputes it from the sources
    df["country"] = pd.Categorical(df["country"], COUNTRIES, ordered=True)
    order = ["country", "year", "population", *sources, "demand_twh", "net_imports_twh"]
    return df.sort_values(["country", "year"]).reset_index(drop=True)[order]


if __name__ == "__main__":
    data = build()
    OUT.parent.mkdir(exist_ok=True)
    data.to_csv(OUT, index=False, float_format="%.4f")
    print(f"wrote {OUT} ({len(data)} rows)")
