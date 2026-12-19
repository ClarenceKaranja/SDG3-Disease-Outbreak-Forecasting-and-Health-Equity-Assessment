/* SDG 3 dashboard. Every figure shown comes from data.js, which src/build.py writes. */
(function () {
  "use strict";
  const { el, svg, lineChart, scatter, choices, countryList, dates } = window.SDGKit;
  const D = window.SDG_DATA, H = D.head;
  const $ = (id) => document.getElementById(id);
  const one = (v) => v.toFixed(1), money = (v) => `$${Math.round(v).toLocaleString("en-GB")}`;
  const last = (s) => s[s.length - 1];

  $("finding").replaceChildren("Fewer children die where more is spent on health, but ",
    el("b", {}, `${H.above_2030} of the ${H.above_now} countries above the UN target for child deaths are on course to miss it in 2030`), ", Kenya included.");

  /* Guess first: 1,000 births as 1,000 dots */
  (function () {
    const COLS = 50, root = svg("svg", { viewBox: "0 0 500 200", "aria-hidden": "true" }), dots = [];
    for (let i = 0; i < 1000; i++) {
      const c = svg("circle", { cx: 5 + (i % COLS) * 10, cy: 5 + Math.floor(i / COLS) * 10, r: 3.4 });
      dots.push(c); root.append(c);
    }
    $("births").append(root);
    const slider = $("guess"), paint = (n, cls) => dots.forEach((d, i) => d.setAttribute("class", i < n ? cls : ""));
    const reset = () => { $("guess-out").textContent = `${slider.value} in 1,000`; paint(+slider.value, "on"); $("answer").textContent = ""; };
    slider.addEventListener("input", reset);
    $("check").addEventListener("click", () => {
      const truth = Math.round(H.kenya_last), off = Math.abs(slider.value - truth);
      paint(truth, "truth");
      $("answer").replaceChildren(off <= 3 ? "Very close. " : `You said ${slider.value}. `, el("b", {}, `It is about ${truth} in 1,000`),
        ` (${H.last}). In 2000 it was ${Math.round(H.kenya_2000)}. The UN target is ${D.target} or fewer by 2030.`);
    });
    reset();
  })();

  /* Spending against survival, sharing one chosen country with the panel below */
  const points = Object.entries(D.spending).map(([id, [x, y, expected, ratio]]) => ({ id, name: D.countries[id].name, x, y, expected, ratio, colour: "var(--c1)" }));
  const verdict = (p) => (p.ratio > 0.9 && p.ratio < 1.1 ? "about what its spending would suggest"
    : p.ratio >= 1.1 ? `${p.ratio.toFixed(1)} times what its spending would suggest (${one(p.expected)})`
      : `${Math.round((1 - p.ratio) * 100)}% below what its spending would suggest (${one(p.expected)})`);
  const at = (x) => Math.exp(D.fit.start + D.fit.slope * Math.log(x));
  const XS = [20, 15000], YS = [1, 250];
  const cross = (y) => Math.exp((Math.log(y) - D.fit.start) / D.fit.slope);
  const ends = [Math.max(XS[0], cross(YS[1])), Math.min(XS[1], cross(YS[0]))];
  const plot = scatter($("scatter"), {
    points, chosen: "KEN", log: true, x: XS, y: YS, height: 430,
    xTicks: [30, 100, 300, 1000, 3000, 10000], xTicksSmall: [30, 300, 3000], yTicks: [1, 3, 10, 25, 50, 100, 250], xTick: money,
    xName: "Health spending per person a year", line: ends.map((x) => [x, at(x)]),
    describe: (p) => `${one(p.y)} deaths per 1,000 births, with ${money(p.x)} spent per person. That is ${verdict(p)}.`,
    columns: [["Country", (p) => p.name], ["Spending per person", (p) => money(p.x)], ["Deaths per 1,000", (p) => one(p.y)], ["Expected", (p) => one(p.expected)], ["Actual ÷ expected", (p) => p.ratio.toFixed(2)]],
    label: `Scatter chart of ${points.length} countries in ${H.spend_year}. Countries that spend more on health usually have fewer child deaths. Sri Lanka does much better than the line and the United States much worse.`,
    onPick: (iso) => pick(iso),
  });
  for (const b of document.querySelectorAll("[data-show]")) b.addEventListener("click", () => pick(b.dataset.show));

  /* Country over time */
  const MEASURE = {
    child: { name: "Child deaths", unit: "deaths before age five per 1,000 births" },
    malaria: { name: "Malaria", unit: "new cases a year per 1,000 people at risk" },
    tb: { name: "Tuberculosis", unit: "new cases a year per 100,000 people" },
  };
  let measure = "child", country = "KEN", lines;
  const picker = $("country");
  countryList(picker, D.countries, Object.fromEntries(Object.entries(D.regions).map(([k, r]) => [k, r.name])), (iso, c) => Object.keys(c.s).length > 0);
  function panel() {
    const c = D.countries[country], M = MEASURE[measure], s = c.s[measure] || [], out = measure === "child" ? D.outlook[country] : null;
    const region = D.regions[c.region], rs = region.s[measure] || [];
    $("country-name").textContent = c.name;
    let text = s.length ? `${one(last(s)[1])} ${M.unit} in ${last(s)[0]}, against ${one(s[0][1])} in ${s[0][0]}.` : `The World Bank has no ${M.name.toLowerCase()} figures for this country.`;
    if (out) text += ` On its ten-year trend it would reach about ${Math.round(out[0])} in 2030, most likely between ${Math.round(out[1])} and ${Math.round(out[2])}. The target is ${D.target}.`;
    else if (measure === "child" && s.length) text += ` It has already met the 2030 target of ${D.target}.`;
    $("says").textContent = text;
    const series = [{ name: c.name, colour: "var(--c1)", values: s }, { name: region.name, colour: "var(--c2)", values: rs }];
    let band = null;
    if (out) { const p = last(s); series.push({ name: "On trend", colour: "var(--c4)", dash: true, values: [p, [2030, out[0]]] }); band = [[p[0], p[1], p[1]], [2030, out[1], out[2]]]; }
    const top = Math.max(1, ...series.flatMap((x) => x.values.map((v) => v[1])));
    const view = { series: series.filter((x) => x.values.length), band, format: one, from: measure === "child" ? 1990 : 2000, to: measure === "child" ? 2030 : H.last,
      rest: s.length ? last(s)[0] : undefined, max: measure === "child" ? Math.max(top, 40) : top, target: measure === "child" ? [D.target, `Target: ${D.target}`] : null, height: 330,
      label: `${c.name}: ${M.unit}.` + (out ? ` The shaded range shows where 2030 is likely to fall: ${Math.round(out[1])} to ${Math.round(out[2])}.` : "") };
    if (lines) lines.update(view); else lines = lineChart($("lines"), view);
  }
  function pick(iso) {
    country = iso; picker.value = iso;
    plot.update({ chosen: iso, empty: `${D.countries[iso].name} has no ${H.spend_year} health spending figure, so it is not on this chart.` });
    panel();
  }
  picker.addEventListener("change", () => pick(picker.value));
  $("measure-tools").append(choices("Show", "measure", Object.entries(MEASURE).map(([k, m]) => [k, m.name]), "child", (k) => { measure = k; panel(); }));
  pick("KEN");

  const t = D.scores.find((r) => r.origins === "2012 to 2018" && r.places === "above target");
  $("test").textContent = `Why a forecast here? It passed a test. Standing in each year from 2012 to 2018 and looking six years ahead, the ten-year trend missed by ${one(t.trend_miss)} deaths per 1,000 on average in countries above the target. Assuming no change missed by ${one(t.no_change_miss)}. The shaded range is the middle 80% of those past misses. A range set on earlier years held ${H.range_held}% of later outcomes.`;
  $("r2").textContent = `Differences in health spending line up with ${Math.round(H.r2 * 100)}% of the differences in child deaths (on a logarithmic scale). That does not prove spending is the cause: richer countries also have better water, schooling and roads.`;
  $("dates").textContent = dates(D.sources);
})();
