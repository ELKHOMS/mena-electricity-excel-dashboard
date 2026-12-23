// The dashboard's calculations, the same definitions as the Excel formulas
// (scripts/build_dashboard.py). Works in the browser and in Node (tests).
(function (root) {
  const SOURCES = [
    ["gas_twh", "Gas"], ["oil_twh", "Oil"], ["coal_twh", "Coal"], ["nuclear_twh", "Nuclear"],
    ["hydro_twh", "Hydro"], ["solar_twh", "Solar"], ["wind_twh", "Wind"], ["other_ren_twh", "Other renewables"],
  ];
  const FOSSIL = ["gas_twh", "oil_twh", "coal_twh"];
  const RENEW = ["hydro_twh", "solar_twh", "wind_twh", "other_ren_twh"];

  function parseCsv(text) {
    const [head, ...lines] = text.trim().split(/\r?\n/);
    const cols = head.split(",");
    return lines.map((line) => {
      const v = line.split(",");
      const row = {};
      cols.forEach((c, i) => { row[c] = c === "country" ? v[i] : Number(v[i]); });
      row.generation = SOURCES.reduce((s, [k]) => s + row[k], 0);
      row.fossil = FOSSIL.reduce((s, k) => s + row[k], 0);
      row.renewables = RENEW.reduce((s, k) => s + row[k], 0);
      row.ren_share = row.generation ? row.renewables / row.generation : 0;
      row.kwh_pp = row.population ? row.generation * 1e9 / row.population : 0;
      return row;
    });
  }

  const find = (rows, country, year) => rows.find((r) => r.country === country && r.year === year);
  const sum = (rows, key, pred) => rows.filter(pred).reduce((s, r) => s + r[key], 0);

  function dashboard(rows, country, year, compare) {
    const r = find(rows, country, year);
    const c = find(rows, country, compare);
    if (!r) return null;
    const gen = r.generation;
    const genC = c ? c.generation : 0;
    const share = (row, k) => (row && row.generation ? row[k] / row.generation : 0);
    const sameYear = rows.filter((x) => x.year === year);
    const kpis = {
      generation: gen,
      generation_change: genC ? gen / genC - 1 : null,
      cagr: genC && year !== compare ? Math.pow(gen / genC, 1 / (year - compare)) - 1 : 0,
      renewables_share: r.ren_share,
      renewables_share_change_pts: c ? (r.ren_share - share(c, "renewables")) * 100 : null,
      solar_wind_share: gen ? (r.solar_twh + r.wind_twh) / gen : 0,
      solar_twh: r.solar_twh, wind_twh: r.wind_twh,
      gas_share: gen ? r.gas_twh / gen : 0,
      kwh_per_person: r.kwh_pp,
      renewables_rank: 1 + sameYear.filter((x) => x.ren_share > r.ren_share).length,
      countries_in_year: sameYear.length,
    };
    const mix = SOURCES.map(([k, label]) => ({
      source: label, twh: r[k], share: gen ? r[k] / gen : 0, change: (gen ? r[k] / gen : 0) - share(c, k),
    }));
    const years = [...new Set(rows.map((x) => x.year))].sort((a, b) => a - b);
    const series = years.map((y) => {
      const x = find(rows, country, y);
      const allGen = sum(rows, "generation", (z) => z.year === y);
      return {
        year: y, generation: x ? x.generation : 0, demand: x ? x.demand_twh : 0,
        sources: SOURCES.map(([k]) => (x ? x[k] : 0)),
        ren_share: x ? x.ren_share : 0,
        mena_ren_share: allGen ? sum(rows, "renewables", (z) => z.year === y) / allGen : 0,
      };
    });
    const countries = [...new Set(rows.map((x) => x.country))];
    const compareAll = countries.map((name) => {
      const x = find(rows, name, year);
      return { country: name, generation: x ? x.generation : 0, ren_share: x ? x.ren_share : 0, kwh_pp: x ? x.kwh_pp : 0 };
    });
    return { kpis, mix, series, compareAll, sources: SOURCES.map(([, l]) => l) };
  }

  const api = { parseCsv, dashboard, SOURCES };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.MenaCalc = api;
})(typeof self !== "undefined" ? self : this);
