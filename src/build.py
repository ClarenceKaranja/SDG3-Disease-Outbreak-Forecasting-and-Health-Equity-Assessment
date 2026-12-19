"""Turn the raw World Bank files into the results tables and the dashboard data.

Run from anywhere:  python src/build.py
"""
import json

import numpy as np
import pandas as pd

import worldbank as wb

MEASURES = {"child": "SH.DYN.MORT", "malaria": "SH.MLR.INCD.P3", "tb": "SH.TBS.INCD"}
SPENDING = "SH.XPD.CHEX.PP.CD"
SPEND_YEAR = 2023                 # latest year with health spending for most countries
TARGET = 25                       # SDG target 3.2: at most 25 under-five deaths per 1,000 births by 2030
HORIZON, LOOKBACK = 6, 10         # 2024 plus six years is 2030
EARLY, RECENT = range(2005, 2012), range(2012, 2019)


def compare_spending(deaths, spending, people):
    """Fit one line through all countries and measure how far each sits from it."""
    table = pd.DataFrame({"deaths": deaths[SPEND_YEAR], "spending": spending[SPEND_YEAR]}).reindex(people.index).dropna()
    x, y = np.log(table["spending"]), np.log(table["deaths"])
    slope, start = np.polyfit(x, y, 1)
    expected = np.exp(start + slope * x)
    fit = {"slope": round(float(slope), 4), "start": round(float(start), 4), "r2": round(float(np.corrcoef(x, y)[0, 1] ** 2), 2)}
    table.insert(0, "country", people["name"])
    table["expected"] = expected.round(1)
    table["ratio"] = (table["deaths"] / expected).round(2)
    table["spending"] = table["spending"].round(0)
    return table.rename_axis("code").reset_index().sort_values("ratio"), fit


def trend(deaths, origin):
    """Carry the last ten years' average yearly change forward by six years."""
    yearly = np.log(deaths[origin] / deaths[origin - LOOKBACK]) / LOOKBACK
    return deaths[origin] * np.exp(HORIZON * yearly)


def backtest(deaths):
    """Forecast from each past year using only earlier years, then compare with what happened."""
    rows = []
    for origin in [*EARLY, *RECENT]:
        forecast, actual = trend(deaths, origin), deaths[origin + HORIZON]
        part = pd.DataFrame({"origin": origin, "year": origin + HORIZON, "start": deaths[origin], "forecast": forecast.round(2),
                             "no_change": deaths[origin], "actual": actual, "ratio": (actual / forecast).round(4)})
        rows.append(part.dropna())
    return pd.concat(rows).rename_axis("code").reset_index()


def score(tests):
    """Average miss of the trend and of 'no change', overall and where deaths are above the target."""
    rows = []
    for label, years in (("2005 to 2011", EARLY), ("2012 to 2018", RECENT)):
        for place, part in (("all countries", tests), ("above target", tests[tests["start"] > TARGET])):
            part = part[part["origin"].isin(years)]
            rows.append((label, place, len(part), part["code"].nunique(),
                         round(float((part["forecast"] - part["actual"]).abs().mean()), 2),
                         round(float((part["no_change"] - part["actual"]).abs().mean()), 2)))
    return pd.DataFrame(rows, columns=["origins", "places", "tests", "countries", "trend_miss", "no_change_miss"])


def spread(tests, years):
    """The middle 80% of past misses, as a ratio of what happened to what was forecast."""
    part = tests[tests["origin"].isin(years) & (tests["start"] > TARGET)]["ratio"]
    return float(part.quantile(0.1)), float(part.quantile(0.9))


def project(deaths, tests, people):
    """2030 range for each country still above the target."""
    last = int(deaths.columns[deaths.notna().any()].max())
    now = deaths[last].dropna()
    now = now[now > TARGET]
    low, high = spread(tests, RECENT)
    middle = trend(deaths.loc[now.index], last)
    out = pd.DataFrame({"country": people["name"].reindex(now.index), "now": now, "middle": middle.round(1),
                        "low": (middle * low).round(1), "high": (middle * high).round(1)})
    return out.rename_axis("code").reset_index(), last, (low, high)


def main():
    """Build everything."""
    raw = {key: wb.load(code) for key, code in MEASURES.items()}
    people = wb.countries(MEASURES["child"])
    deaths, spending = raw["child"].reindex(people.index), wb.load(SPENDING)
    compared, fit = compare_spending(deaths, spending, people)
    tests = backtest(deaths)
    scores = score(tests)
    future, last, band = project(deaths, tests, people)

    # Would the method's range have held? Set it on early tests, then check it on later ones.
    low, high = spread(tests, EARLY)
    later = tests[tests["origin"].isin(RECENT) & (tests["start"] > TARGET)]["ratio"]
    held = float(later.between(low, high).mean())

    ratio = compared.set_index("code")["ratio"]
    kenya = future.set_index("code").loc["KEN"]
    world = raw["malaria"].loc["WLD"]
    head = {
        "last": last, "spend_year": SPEND_YEAR, "countries": len(compared), "r2": fit["r2"],
        "ratio_lka": ratio["LKA"], "ratio_usa": ratio["USA"], "ratio_ken": ratio["KEN"],
        "world_1990": deaths_at(raw["child"], "WLD", 1990), "world_last": deaths_at(raw["child"], "WLD", last),
        "kenya_2000": deaths_at(raw["child"], "KEN", 2000), "kenya_last": deaths_at(raw["child"], "KEN", last),
        "kenya_2030": kenya["middle"], "kenya_2030_low": kenya["low"], "kenya_2030_high": kenya["high"],
        "above_now": len(future), "above_2030": int((future["middle"] > TARGET).sum()),
        "above_2030_sure": int((future["low"] > TARGET).sum()),
        "malaria_2015": round(float(world[2015]), 1), "malaria_last": round(float(world.dropna().iloc[-1]), 1),
        "range_held": round(100 * held),
    }
    head = {k: int(v) if isinstance(v, (int, np.integer)) else float(v) for k, v in head.items()}

    series = pd.concat(
        [table.loc[table.index.isin([*people.index, *wb.REGIONS])].rename_axis("code").reset_index()
         .melt("code", var_name="year", value_name="value").dropna().assign(measure=key) for key, table in raw.items()])
    series = series[series["year"] >= 1990].assign(value=lambda d: d["value"].round(1))
    series = series.sort_values(["measure", "code", "year"])[["measure", "code", "year", "value"]]

    for name, table in {"measures": series, "spending": compared, "forecast_tests": tests,
                        "forecast_scores": scores, "outlook_2030": future}.items():
        wb.write_table(name, table)
    wb.write_json(wb.ROOT / "results" / "headline.json", head)

    nested = {}
    for (code, key), part in series.groupby(["code", "measure"]):
        nested.setdefault(code, {})[key] = part[["year", "value"]].to_numpy().tolist()
    wb.write_dashboard({
        "goal": 3, "head": head, "fit": fit, "target": TARGET,
        "regions": {c: {"name": n, "s": nested[c]} for c, n in wb.REGIONS.items() if c in nested},
        "countries": {c: {"name": r["name"], "region": r["region"], "s": nested.get(c, {})} for c, r in people.iterrows()},
        "spending": {r["code"]: [r["spending"], r["deaths"], r["expected"], r["ratio"]] for _, r in compared.iterrows()},
        "outlook": {r["code"]: [r["middle"], r["low"], r["high"]] for _, r in future.iterrows()},
        "scores": scores.to_dict("records"),
    })
    print(json.dumps(head, indent=2))
    print(scores.to_string(index=False), "\nrange", [round(b, 3) for b in band])


def deaths_at(table, code, year):
    """One value, rounded for display."""
    return round(float(table.loc[code, year]), 1)


if __name__ == "__main__":
    main()
