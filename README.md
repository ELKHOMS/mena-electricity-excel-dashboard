# MENA Electricity Dashboard (Excel)

An interactive Excel dashboard on how 12 Middle East and North Africa countries make their electricity, 2000-2024, built on **real public data** from Our World in Data. Pick a country and two years in the yellow cells and every tile, table and chart recalculates. No macros, no pivot refresh: everything is formulas.

**[Download the workbook](MENA_Electricity_Dashboard.xlsx)** (opens in Excel, LibreOffice or Google Sheets).

**Live web version:** https://elkhoms-mena-electricity.pages.dev — the same dashboard in the browser, computed with the same definitions as the Excel formulas (`web/calc.js`, checked against the workbook by `tests/test_web.py`). Build it with `python scripts/build_web.py`.

![Dashboard for Egypt, 2024](docs/images/dashboard.png)

## What the data says (2024)

- **Egypt** generated **237.4 TWh**, 39% more than in 2014 (3.3% a year). Gas made **81%** of it. Renewables were **11.2%** (hydro 6.1%, solar 2.6%, wind 2.6%), up 2.6 points since 2014.
- **Morocco (24.4%) and Jordan (24.1%)** lead the region on renewables, almost all from solar and wind. Morocco went from 5.6% in 2000 to 24.4%. Egypt is third.
- **Saudi Arabia** is the biggest producer (454.6 TWh, a third of the 12-country total) with 2.2% renewables. Algeria (1.1%) and Libya (0.0%) are almost entirely fossil.
- Across the 12 countries, solar and wind grew from 4.1 TWh in 2014 to **61.6 TWh** in 2024, lifting the renewables share of the total from 2.4% to **5.5%**.
- Generation per person ranges from **1,113 kWh in Morocco** to **18,744 kWh in Kuwait**, a 17× gap; Egypt is at 2,037.

These figures come straight from the workbook's formulas and are checked in [`tests/`](tests) against a separate pandas calculation.

## Inside the workbook

| Sheet | What it holds |
|---|---|
| **Dashboard** | 3 input cells with drop-down lists, 7 KPI tiles, the generation-mix table with change vs the comparison year, and 4 charts |
| **Calc** | formula-only helper tables that feed the charts: the selected country's yearly series and an all-country comparison for the selected year |
| **Data** | an Excel Table (`tblElectricity`), one row per country and year: source data in blue, calculated columns in black |
| **About** | source, license, definitions and assumptions |

Excel skills used: `SUMIFS`, `COUNTIFS` (rank without sorting), `INDEX`/`MATCH` on a helper key, `IFERROR`, `TEXT` for dynamic labels, compound annual growth rate, data validation lists, conditional-format data bars, an Excel Table, linked charts (line, stacked column, bar), print-ready layout. No volatile or Excel-365-only functions, so it also works in older Excel and LibreOffice.

### A few formulas

```
Generation tile      =SUMIFS(Data!$N$2:$N$301, Data!$A$2:$A$301, $C$5, Data!$B$2:$B$301, $C$6)
Growth per year      =IFERROR((B10 / <generation in C7>)^(1/($C$6-$C$7)) - 1, 0)
Renewables rank      =1 + COUNTIFS(Data!$B$2:$B$301, $C$6, Data!$Q$2:$Q$301, ">"&D10)
Country comparison   =IFERROR(INDEX(Data!$Q$2:$Q$301, MATCH($A30&"|"&Dashboard!$C$6, Data!$T$2:$T$301, 0)), 0)
```

## Rebuild it

```bash
pip install -r requirements.txt
python scripts/get_data.py          # downloads OWID data, keeps 12 countries, 2000-2024
python scripts/build_dashboard.py   # writes MENA_Electricity_Dashboard.xlsx
pytest                              # 6 tests
```

The workbook in the repository has been recalculated once (with LibreOffice) so it shows numbers even in viewers that don't calculate formulas.

## Data and license

Source: [Our World in Data energy dataset](https://github.com/owid/energy-data), based on Ember and the Energy Institute Statistical Review of World Energy, licensed **CC BY 4.0**. Details and the changes made are in [`data/SOURCE-AND-LICENSE.md`](data/SOURCE-AND-LICENSE.md). A blank source value is read as zero generation from that source. Generation is where electricity is produced, so compare it with the Demand and Net imports columns.

Code: MIT.
