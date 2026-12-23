"""Build MENA_Electricity_Dashboard.xlsx from data/mena_electricity_2000_2024.csv.

    python scripts/build_dashboard.py

Every figure on the Dashboard is an Excel formula (SUMIFS, INDEX/MATCH, COUNTIFS) over the Data sheet,
so picking another country or year in the yellow cells recalculates the tiles, tables and charts.
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.comments import Comment
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "mena_electricity_2000_2024.csv"
OUT = ROOT / "MENA_Electricity_Dashboard.xlsx"
CREDIT = ("Source: Our World in Data, based on Ember and the Energy Institute Statistical Review of World Energy "
          "(CC BY 4.0). Data downloaded Dec 2026.")

FONT = "Arial"
NAVY, BLUE, GREY, LIGHT = "0F172A", "2563EB", "64748B", "F1F5F9"
F = lambda **kw: Font(name=FONT, **kw)  # noqa: E731
THIN = Side(style="thin", color="E2E8F0")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
INPUT_FILL = PatternFill("solid", fgColor="FFFF00")
TILE_FILL = PatternFill("solid", fgColor=LIGHT)
HEAD_FILL = PatternFill("solid", fgColor=NAVY)

SOURCES = [  # (Data column header, label)
    ("Gas (TWh)", "Gas"), ("Oil (TWh)", "Oil"), ("Coal (TWh)", "Coal"), ("Nuclear (TWh)", "Nuclear"),
    ("Hydro (TWh)", "Hydro"), ("Solar (TWh)", "Solar"), ("Wind (TWh)", "Wind"), ("Other renewables (TWh)", "Other renewables"),
]
COLOURS = ["94A3B8", "475569", "1E293B", "A855F7", "0EA5E9", "F59E0B", "10B981", "84CC16"]


def build() -> Path:
    df = pd.read_csv(SRC)
    countries = list(dict.fromkeys(df["country"]))
    years = sorted(df["year"].unique())
    n = len(df)
    last = n + 1  # last data row

    wb = Workbook()
    dash = wb.active
    dash.title = "Dashboard"
    calc = wb.create_sheet("Calc")
    data = wb.create_sheet("Data")
    lists = wb.create_sheet("Lists")
    about = wb.create_sheet("About")

    # ------------------------------------------------------------------ Data
    heads = ["Country", "Year", "Population", *[h for h, _ in SOURCES], "Demand (TWh)", "Net imports (TWh)",
             "Generation (TWh)", "Fossil (TWh)", "Renewables (TWh)", "Renewables share", "Solar + wind share",
             "kWh per person", "Key"]
    data.append(heads)
    for i, r in enumerate(df.itertuples(index=False), start=2):
        data.append([r.country, int(r.year), int(r.population), r.gas_twh, r.oil_twh, r.coal_twh, r.nuclear_twh,
                     r.hydro_twh, r.solar_twh, r.wind_twh, r.other_ren_twh, r.demand_twh, r.net_imports_twh,
                     f"=SUM(D{i}:K{i})", f"=SUM(D{i}:F{i})", f"=SUM(H{i}:K{i})",
                     f"=IFERROR(P{i}/N{i},0)", f"=IFERROR((I{i}+J{i})/N{i},0)", f"=IFERROR(N{i}*10^9/C{i},0)",
                     f'=A{i}&"|"&B{i}'])
    for c in range(1, len(heads) + 1):
        data.cell(1, c).font = F(bold=True, color="FFFFFF")
        data.column_dimensions[get_column_letter(c)].width = 13 if c > 2 else 20
    for row in data.iter_rows(min_row=2, max_row=last):
        for cell in row:
            cell.font = F(color="0000FF") if cell.column <= 13 else F()  # blue = source data, black = formulas
        row[2].number_format = "#,##0"
        for cell in row[3:16]:
            cell.number_format = "#,##0.00"
        row[16].number_format = row[17].number_format = "0.0%"
        row[18].number_format = "#,##0"
    tbl = Table(displayName="tblElectricity", ref=f"A1:{get_column_letter(len(heads))}{last}")
    tbl.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    data.add_table(tbl)
    data.freeze_panes = "C2"
    data.cell(1, 14).comment = Comment("Generation = sum of the eight sources (columns D:K).", "Anas")

    rng = lambda col: f"Data!${col}$2:${col}${last}"  # noqa: E731

    # ------------------------------------------------------------------ Lists
    lists["A1"], lists["B1"] = "Countries", "Years"
    for i, c in enumerate(countries, start=2):
        lists.cell(i, 1, c)
    for i, y in enumerate(years, start=2):
        lists.cell(i, 2, int(y))
    lists.sheet_state = "hidden"

    # ------------------------------------------------------------------ Dashboard: inputs
    dash.sheet_view.showGridLines = False
    widths = {"A": 2, "B": 19, "C": 17, "D": 17, "E": 17, "F": 17, "G": 17, "H": 17, "I": 2, "J": 20, "K": 13, "L": 13, "M": 13}
    for col, w in widths.items():
        dash.column_dimensions[col].width = w
    dash["B2"] = "MENA Electricity Dashboard"
    dash["B2"].font = F(bold=True, size=20, color=NAVY)
    dash["B3"] = "How 12 Middle East and North Africa countries make their electricity, 2000-2024."
    dash["B3"].font = F(size=11, color=GREY)

    inputs = [("B5", "Country", "C5", "Egypt"), ("B6", "Year", "C6", 2024), ("B7", "Compare with year", "C7", 2014)]
    for lab, text, cell, val in inputs:
        dash[lab] = text
        dash[lab].font = F(bold=True, color=NAVY)
        dash[cell] = val
        dash[cell].font = F(bold=True, color="0000FF")
        dash[cell].fill = INPUT_FILL
        dash[cell].border = BOX
        dash[cell].alignment = Alignment(horizontal="center")
    dash["D5"] = "← pick in the yellow cells; everything below updates"
    dash["D5"].font = F(italic=True, size=9, color=GREY)
    dv_c = DataValidation(type="list", formula1=f"=Lists!$A$2:$A${len(countries) + 1}", allow_blank=False)
    dv_y = DataValidation(type="list", formula1=f"=Lists!$B$2:$B${len(years) + 1}", allow_blank=False)
    dash.add_data_validation(dv_c)
    dash.add_data_validation(dv_y)
    dv_c.add("C5")
    dv_y.add("C6")
    dv_y.add("C7")

    def at(col: str, year_cell: str = "$C$6") -> str:
        return f"SUMIFS({rng(col)},{rng('A')},$C$5,{rng('B')},{year_cell})"

    # ------------------------------------------------------------------ Dashboard: KPI tiles
    tiles = [
        ("Generation", f"={at('N')}", '#,##0.0" TWh"',
         f'=IFERROR(TEXT(B10/{at("N", "$C$7")}-1,"+0%;-0%")&" vs "&$C$7,"")'),
        ("Growth per year", f'=IFERROR((B10/{at("N", "$C$7")})^(1/($C$6-$C$7))-1,0)', "0.0%",
         '="average, "&$C$7&"-"&$C$6'),
        ("Renewables share", f"=IFERROR({at('P')}/B10,0)", "0.0%",
         f'=IFERROR(TEXT((D10-{at("P", "$C$7")}/{at("N", "$C$7")})*100,"+0.0;-0.0")&" pts vs "&$C$7,"")'),
        ("Solar + wind share", f"=IFERROR(({at('I')}+{at('J')})/B10,0)", "0.0%",
         f'=IFERROR("solar "&TEXT({at("I")},"0.0")&" · wind "&TEXT({at("J")},"0.0")&" TWh","")'),
        ("Gas share", f"=IFERROR({at('D')}/B10,0)", "0.0%", '="of generation"'),
        ("kWh per person", f"={at('S')}", "#,##0", '="generation ÷ population"'),
        ("Renewables rank", f'=1+COUNTIFS({rng("B")},$C$6,{rng("Q")},">"&D10)', '"#"0',
         f'="of "&COUNTIFS({rng("B")},$C$6)&" countries"'),
    ]
    for j, (label, formula, fmt, sub) in enumerate(tiles):
        col = get_column_letter(2 + j)
        for r in (9, 10, 11):
            dash[f"{col}{r}"].fill = TILE_FILL
            dash[f"{col}{r}"].border = BOX
            dash[f"{col}{r}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        dash[f"{col}9"] = label
        dash[f"{col}9"].font = F(size=9, bold=True, color=GREY)
        dash[f"{col}10"] = formula
        dash[f"{col}10"].font = F(size=16, bold=True, color=NAVY)
        dash[f"{col}10"].number_format = fmt
        dash[f"{col}11"] = sub
        dash[f"{col}11"].font = F(size=8, color=GREY)
    # tiles in B..H; B10 is generation, D10 is renewables share (used above)
    dash.row_dimensions[10].height = 26

    # ------------------------------------------------------------------ Dashboard: mix table
    dash["J5"] = '="Generation mix, "&$C$5&", "&$C$6'
    dash["J5"].font = F(bold=True, color=NAVY)
    for c, h in zip("JKLM", ["Source", "TWh", "Share", '="vs "&$C$7']):
        dash[f"{c}6"] = h
        dash[f"{c}6"].font = F(bold=True, color="FFFFFF")
        dash[f"{c}6"].fill = HEAD_FILL
    for k, (head, label) in enumerate(SOURCES):
        r = 7 + k
        col = get_column_letter(4 + k)  # Data columns D..K
        dash[f"J{r}"] = label
        dash[f"K{r}"] = f"={at(col)}"
        dash[f"L{r}"] = f"=IFERROR(K{r}/$K$15,0)"
        dash[f"M{r}"] = f'=IFERROR(L{r}-{at(col, "$C$7")}/{at("N", "$C$7")},0)'
        for c in "JKLM":
            dash[f"{c}{r}"].font = F()
            dash[f"{c}{r}"].border = BOX
        dash[f"K{r}"].number_format = "#,##0.0"
        dash[f"L{r}"].number_format = "0.0%"
        dash[f"M{r}"].number_format = '+0.0%;-0.0%;"-"'
    dash["J15"] = "Total"
    dash["K15"] = "=SUM(K7:K14)"
    dash["L15"] = "=SUM(L7:L14)"
    for c in "JKL":
        dash[f"{c}15"].font = F(bold=True)
        dash[f"{c}15"].border = BOX
    dash["K15"].number_format = "#,##0.0"
    dash["L15"].number_format = "0.0%"
    dash["J16"] = '="Check: total equals the Generation tile → "&IF(ABS(K15-B10)<0.001,"OK","CHECK")'
    dash["J16"].font = F(size=8, color=GREY)
    dash.conditional_formatting.add("L7:L14", DataBarRule(start_type="num", start_value=0, end_type="num",
                                                          end_value=1, color=BLUE))

    # ------------------------------------------------------------------ Calc: time series for the selected country
    calc["A1"] = "Time series for the country picked on the Dashboard (formulas only, feeds the charts)"
    calc["A1"].font = F(bold=True)
    head = ["Year", "Generation (TWh)", *[lab for _, lab in SOURCES], "Renewables share",
            "MENA renewables share", "Demand (TWh)"]
    for c, h in enumerate(head, start=1):
        calc.cell(2, c, h).font = F(bold=True)
        calc.column_dimensions[get_column_letter(c)].width = 14
    sel = "Dashboard!$C$5"
    for i, y in enumerate(years, start=3):
        calc.cell(i, 1, int(y))
        calc.cell(i, 2, f"=SUMIFS({rng('N')},{rng('A')},{sel},{rng('B')},$A{i})").number_format = "#,##0.0"
        for k in range(len(SOURCES)):
            col = get_column_letter(4 + k)
            calc.cell(i, 3 + k, f"=SUMIFS({rng(col)},{rng('A')},{sel},{rng('B')},$A{i})").number_format = "#,##0.0"
        calc.cell(i, 11, f"=IFERROR(SUM(G{i}:J{i})/B{i},0)").number_format = "0.0%"
        calc.cell(i, 12, f"=IFERROR(SUMIFS({rng('P')},{rng('B')},$A{i})/SUMIFS({rng('N')},{rng('B')},$A{i}),0)"
                  ).number_format = "0.0%"
        calc.cell(i, 13, f"=SUMIFS({rng('L')},{rng('A')},{sel},{rng('B')},$A{i})").number_format = "#,##0.0"
    t_last = 2 + len(years)

    # comparison block: every country in the selected year
    cmp0 = t_last + 3
    calc.cell(cmp0 - 1, 1, "All countries in the selected year").font = F(bold=True)
    for c, h in enumerate(["Country", "Generation (TWh)", "Renewables share", "kWh per person"], start=1):
        calc.cell(cmp0, c, h).font = F(bold=True)
    for i, country in enumerate(countries, start=cmp0 + 1):
        calc.cell(i, 1, country)
        key = f'$A{i}&"|"&Dashboard!$C$6'
        for c, col, fmt in ((2, "N", "#,##0.0"), (3, "Q", "0.0%"), (4, "S", "#,##0")):
            calc.cell(i, c, f"=IFERROR(INDEX({rng(col)},MATCH({key},{rng('T')},0)),0)").number_format = fmt
    cmp_last = cmp0 + len(countries)
    for row in calc.iter_rows(min_row=3, max_row=cmp_last):
        for cell in row:
            if cell.font.name != FONT:
                cell.font = F()

    # ------------------------------------------------------------------ charts
    def tidy(ch, title, ytitle=None, yfmt=None):
        ch.title = title
        ch.style = 2
        ch.roundedCorners = False
        ch.height, ch.width = 7.5, 16.3
        if ch.legend is not None:
            ch.legend.position = "b"
            ch.legend.overlay = False
        if hasattr(ch, "x_axis"):
            ch.x_axis.delete = False
            ch.y_axis.delete = False
            if ytitle:
                ch.y_axis.title = ytitle
            if yfmt:
                ch.y_axis.number_format = yfmt
                ch.y_axis.numFmt.sourceLinked = False
            ch.y_axis.majorGridlines.spPr = None
        if isinstance(ch, LineChart):
            for series in ch.series:
                series.smooth = False
        return ch

    years_ref = Reference(calc, min_col=1, min_row=3, max_row=t_last)

    gen = LineChart()
    gen.add_data(Reference(calc, min_col=2, min_row=2, max_row=t_last), titles_from_data=True)
    gen.add_data(Reference(calc, min_col=13, min_row=2, max_row=t_last), titles_from_data=True)
    gen.set_categories(years_ref)
    gen.series[0].graphicalProperties.line.solidFill = BLUE
    gen.series[0].graphicalProperties.line.width = 32000
    gen.series[1].graphicalProperties.line.solidFill = "F59E0B"
    gen.series[1].graphicalProperties.line.dashStyle = "dash"
    tidy(gen, "Electricity generation and demand (TWh)", "TWh", "#,##0")
    dash.add_chart(gen, "B18")

    mix = BarChart()
    mix.type, mix.grouping, mix.overlap, mix.gapWidth = "col", "stacked", 100, 40
    mix.add_data(Reference(calc, min_col=3, max_col=10, min_row=2, max_row=t_last), titles_from_data=True)
    mix.set_categories(years_ref)
    for s, colour in zip(mix.series, COLOURS):
        s.graphicalProperties.solidFill = colour
        s.graphicalProperties.line.solidFill = colour
    tidy(mix, "Generation by source (TWh)", "TWh", "#,##0")
    dash.add_chart(mix, "G18")

    ren = LineChart()
    ren.add_data(Reference(calc, min_col=11, max_col=12, min_row=2, max_row=t_last), titles_from_data=True)
    ren.set_categories(years_ref)
    ren.series[0].graphicalProperties.line.solidFill = "10B981"
    ren.series[0].graphicalProperties.line.width = 32000
    ren.series[1].graphicalProperties.line.solidFill = GREY
    ren.series[1].graphicalProperties.line.dashStyle = "dash"
    tidy(ren, "Renewables share vs the 12-country total", None, "0%")
    dash.add_chart(ren, "B34")

    cmp = BarChart()
    cmp.type, cmp.gapWidth = "bar", 40
    cmp.add_data(Reference(calc, min_col=3, min_row=cmp0, max_row=cmp_last), titles_from_data=True)
    cmp.set_categories(Reference(calc, min_col=1, min_row=cmp0 + 1, max_row=cmp_last))
    cmp.series[0].graphicalProperties.solidFill = BLUE
    cmp.legend = None
    tidy(cmp, "Renewables share by country, selected year", None, "0%")
    cmp.y_axis.scaling.min = 0
    cmp.x_axis.scaling.orientation = "maxMin"  # first country on top
    cmp.x_axis.tickLblSkip = 1
    dash.add_chart(cmp, "G34")

    dash["B50"] = CREDIT
    dash["B50"].font = F(size=8, italic=True, color=GREY)
    dash["B51"] = "Legend: yellow cells = inputs you can change · blue text on the Data sheet = source data · black = formulas."
    dash["B51"].font = F(size=8, color=GREY)
    dash.freeze_panes = "A8"
    dash.print_area = "A1:M51"
    dash.page_setup.orientation = "landscape"
    dash.page_setup.fitToWidth = dash.page_setup.fitToHeight = 1
    dash.sheet_properties.pageSetUpPr.fitToPage = True

    # ------------------------------------------------------------------ About
    about.sheet_view.showGridLines = False
    about.column_dimensions["A"].width = 26
    about.column_dimensions["B"].width = 110
    rows = [
        ("MENA Electricity Dashboard", ""),
        ("What it shows", "Electricity generation by source, demand, renewables share and generation per person for 12 "
                          "MENA countries, 2000-2024."),
        ("How to use", "On the Dashboard, pick a country and two years in the yellow cells. Tiles, the mix table and "
                       "all four charts recalculate."),
        ("Countries", ", ".join(countries)),
        ("Source", CREDIT),
        ("Data sheet", "One row per country and year. Columns C-M are source data (blue); N-T are formulas: "
                       "Generation = sum of the 8 sources, Renewables = hydro + solar + wind + other renewables "
                       "(incl. biofuel), shares = TWh ÷ generation, kWh per person = generation × 10^9 ÷ population."),
        ("Calc sheet", "Formula-only helper tables that feed the charts (SUMIFS by year for the selected country; "
                       "INDEX/MATCH for the country comparison)."),
        ("Assumptions", "A blank source in the original data is read as 0 TWh (the country reports no generation "
                        "from it). Growth per year is the compound annual growth rate between the two chosen years."),
        ("Limits", "Generation is where electricity is produced, not consumed: compare with Demand and Net imports. "
                   "Small differences from national statistics are normal."),
    ]
    for r, (a, b) in enumerate(rows, start=1):
        about.cell(r, 1, a).font = F(bold=True, size=16 if r == 1 else 10, color=NAVY)
        about.cell(r, 2, b).font = F()
        about.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
        about.cell(r, 1).alignment = Alignment(vertical="top")

    for ws in (calc, lists):
        for row in ws.iter_rows():
            for cell in row:
                if cell.font is None or cell.font.name != FONT:
                    cell.font = F(bold=bool(cell.font and cell.font.bold))
    wb.active = 0
    wb.save(OUT)
    return OUT


if __name__ == "__main__":
    print("wrote", build())
