(async function () {
  const $ = (id) => document.getElementById(id);
  const COLOURS = ["#94A3B8", "#475569", "#1E293B", "#A855F7", "#0EA5E9", "#F59E0B", "#10B981", "#84CC16"];
  const rows = MenaCalc.parseCsv(await (await fetch("mena_electricity_2000_2024.csv")).text());
  const countries = [...new Set(rows.map((r) => r.country))];
  const years = [...new Set(rows.map((r) => r.year))].sort((a, b) => a - b);
  const fill = (el, items, value) => { el.innerHTML = items.map((x) => `<option${x === value ? " selected" : ""}>${x}</option>`).join(""); };
  const params = new URLSearchParams(location.search);
  fill($("country"), countries, params.get("country") || "Egypt");
  fill($("year"), years, Number(params.get("year")) || 2024);
  fill($("compare"), years, Number(params.get("compare")) || 2014);

  const pct = (x, d = 1) => (x * 100).toFixed(d) + "%";
  const signed = (x, d = 1, suffix = "") => (x >= 0 ? "+" : "") + x.toFixed(d) + suffix;
  const charts = {};
  const opts = (extra = {}) => ({ responsive: true, maintainAspectRatio: true, aspectRatio: 2, animation: false,
    plugins: { legend: { position: "bottom", labels: { boxWidth: 12 } } }, ...extra });
  const pctAxis = { ticks: { callback: (v) => Math.round(v * 100) + "%" }, beginAtZero: true };

  function draw(id, config) {
    if (charts[id]) charts[id].destroy();
    charts[id] = new Chart($(id), config);
  }

  function update() {
    const country = $("country").value, year = Number($("year").value), compare = Number($("compare").value);
    history.replaceState(null, "", `?country=${encodeURIComponent(country)}&year=${year}&compare=${compare}`);
    const d = MenaCalc.dashboard(rows, country, year, compare);
    const k = d.kpis;
    const tiles = [
      ["Generation", k.generation.toLocaleString("en-US", { maximumFractionDigits: 1 }) + " TWh",
        k.generation_change === null ? "" : `${signed(k.generation_change * 100, 0, "%")} vs ${compare}`],
      ["Growth per year", pct(k.cagr), `average, ${compare}-${year}`],
      ["Renewables share", pct(k.renewables_share), k.renewables_share_change_pts === null ? "" : `${signed(k.renewables_share_change_pts)} pts vs ${compare}`],
      ["Solar + wind share", pct(k.solar_wind_share), `solar ${k.solar_twh.toFixed(1)} · wind ${k.wind_twh.toFixed(1)} TWh`],
      ["Gas share", pct(k.gas_share), "of generation"],
      ["kWh per person", Math.round(k.kwh_per_person).toLocaleString("en-US"), "generation ÷ population"],
      ["Renewables rank", "#" + k.renewables_rank, `of ${k.countries_in_year} countries`],
    ];
    $("tiles").innerHTML = tiles.map(([l, v, s]) => `<div class="tile"><div class="l">${l}</div><div class="v">${v}</div><div class="s">${s}</div></div>`).join("");

    $("mix-title").textContent = `Generation mix, ${country}, ${year}`;
    $("mix").innerHTML = `<tr><th>Source</th><th>TWh</th><th>Share</th><th>vs ${compare}</th></tr>` +
      d.mix.map((m) => `<tr><td>${m.source}</td><td>${m.twh.toFixed(1)}</td><td><span class="bar" style="width:${Math.round(m.share * 80)}px"></span>${pct(m.share)}</td><td>${Math.abs(m.change) < 0.0005 ? "-" : signed(m.change * 100, 1, "%")}</td></tr>`).join("") +
      `<tr class="total"><td>Total</td><td>${k.generation.toFixed(1)}</td><td>${pct(d.mix.reduce((s, m) => s + m.share, 0))}</td><td></td></tr>`;

    const labels = d.series.map((s) => s.year);
    draw("c-gen", { type: "line", data: { labels, datasets: [
      { label: "Generation (TWh)", data: d.series.map((s) => s.generation), borderColor: "#2563EB", borderWidth: 3, pointRadius: 0 },
      { label: "Demand (TWh)", data: d.series.map((s) => s.demand), borderColor: "#F59E0B", borderDash: [6, 4], pointRadius: 0 },
    ] }, options: opts() });
    draw("c-mix", { type: "bar", data: { labels, datasets: d.sources.map((name, i) => ({
      label: name, data: d.series.map((s) => s.sources[i]), backgroundColor: COLOURS[i] })) },
      options: opts({ scales: { x: { stacked: true }, y: { stacked: true } } }) });
    draw("c-ren", { type: "line", data: { labels, datasets: [
      { label: "Renewables share", data: d.series.map((s) => s.ren_share), borderColor: "#10B981", borderWidth: 3, pointRadius: 0 },
      { label: "MENA renewables share", data: d.series.map((s) => s.mena_ren_share), borderColor: "#64748B", borderDash: [6, 4], pointRadius: 0 },
    ] }, options: opts({ scales: { y: pctAxis } }) });
    $("cmp-title").textContent = `Renewables share by country, ${year}`;
    draw("c-cmp", { type: "bar", data: { labels: d.compareAll.map((c) => c.country), datasets: [{
      label: "Renewables share", data: d.compareAll.map((c) => c.ren_share),
      backgroundColor: d.compareAll.map((c) => (c.country === country ? "#F59E0B" : "#2563EB")) }] },
      options: opts({ indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: pctAxis } }) });
  }
  ["country", "year", "compare"].forEach((id) => $(id).addEventListener("change", update));
  update();
})();
