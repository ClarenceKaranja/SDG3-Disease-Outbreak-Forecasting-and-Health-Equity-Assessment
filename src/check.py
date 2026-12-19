"""Check the published figures against the raw files, without using build.py.

Run:  python src/check.py
"""
import math
import sys
from statistics import linear_regression, mean, correlation

from checklib import expect, finish, headline, opening, read, series_match, table, text

CODES = {"child": "SH.DYN.MORT", "malaria": "SH.MLR.INCD.P3", "tb": "SH.TBS.INCD"}
TARGET = 25


def quantile(values, q):
    """Linear-interpolated quantile."""
    values = sorted(values)
    spot = q * (len(values) - 1)
    low = math.floor(spot)
    return values[low] + (spot - low) * (values[min(low + 1, len(values) - 1)] - values[low])


def carried(row, origin):
    """Ten-year average yearly change, carried forward six years."""
    return row[origin] * (row[origin] / row[origin - 10]) ** 0.6


def main():
    """Run every check."""
    head, data = opening()
    raw = {key: read(code) for key, code in CODES.items()}
    spending, child, real = read("SH.XPD.CHEX.PP.CD"), raw["child"], list(data["countries"])
    year, last = head["spend_year"], max(child["KEN"])

    both = [c for c in real if year in child.get(c, {}) and year in spending.get(c, {})]
    x, y = [math.log(spending[c][year]) for c in both], [math.log(child[c][year]) for c in both]
    line = linear_regression(x, y)
    ratio = {c: child[c][year] / math.exp(line.intercept + line.slope * a) for c, a in zip(both, x)}
    expect(all(abs(data["spending"][c][3] - ratio[c]) < 0.0051 for c in both) and len(data["spending"]) == len(both),
           f"all {len(both)} comparisons with spending match a fresh calculation")

    def misses(years, high_only):
        out = []
        for c in real:
            row = child.get(c, {})
            for o in years:
                if {o, o - 10, o + 6} <= set(row) and (not high_only or row[o] > TARGET):
                    out.append((abs(carried(row, o) - row[o + 6]), abs(row[o] - row[o + 6]), row[o + 6] / carried(row, o)))
        return out
    early, recent = misses(range(2005, 2012), True), misses(range(2012, 2019), True)
    for shown in data["scores"]:
        years = range(2005, 2012) if shown["origins"].startswith("2005") else range(2012, 2019)
        part = misses(years, shown["places"] == "above target")
        expect(len(part) == shown["tests"] and abs(mean(p[0] for p in part) - shown["trend_miss"]) < 0.011
               and abs(mean(p[1] for p in part) - shown["no_change_miss"]) < 0.011,
               f"forecast test, {shown['places']}, {shown['origins']}: trend {shown['trend_miss']}, no change {shown['no_change_miss']}")
        expect(shown["trend_miss"] < shown["no_change_miss"], "  the trend beats no change")
    bounds = quantile([p[2] for p in early], 0.1), quantile([p[2] for p in early], 0.9)
    held = 100 * mean(bounds[0] <= p[2] <= bounds[1] for p in recent)

    low, high = quantile([p[2] for p in recent], 0.1), quantile([p[2] for p in recent], 0.9)
    above = {c: carried(child[c], last) for c in real if child.get(c, {}).get(last, 0) > TARGET}
    off = [c for c, v in above.items() if max(abs(a - b) for a, b in zip(data["outlook"][c], (v, v * low, v * high))) > 0.06]
    expect(not off and set(above) == set(data["outlook"]), f"2030 ranges for {len(above)} countries match a fresh calculation")

    malaria = raw["malaria"]["WLD"]
    headline(head, {
        "last": last, "spend_year": 2023, "countries": len(both), "r2": correlation(x, y) ** 2,
        "ratio_lka": ratio["LKA"], "ratio_usa": ratio["USA"], "ratio_ken": ratio["KEN"],
        "world_1990": child["WLD"][1990], "world_last": child["WLD"][last],
        "kenya_2000": child["KEN"][2000], "kenya_last": child["KEN"][last],
        "kenya_2030": above["KEN"], "kenya_2030_low": above["KEN"] * low, "kenya_2030_high": above["KEN"] * high,
        "above_now": len(above), "above_2030": sum(round(v, 1) > TARGET for v in above.values()),
        "above_2030_sure": sum(round(v * low, 1) > TARGET for v in above.values()),
        "malaria_2015": malaria[2015], "malaria_last": malaria[max(malaria)], "range_held": held,
    }, {"r2": 0.0051, "ratio_lka": 0.0051, "ratio_usa": 0.0051, "ratio_ken": 0.0051, "range_held": 0.51, "kenya_2030_high": 0.06, "kenya_2030_low": 0.06})
    series_match(data, raw, 1990)

    claim = (f"Fewer children die where more is spent on health, but {head['above_2030']} of the {head['above_now']} countries above "
             "the UN target for child deaths are on course to miss it in 2030, Kenya included.")
    for path in ("dashboard/index.html", "README.md"):
        expect(claim in text(path), f"{path} states the computed finding")
    tests = table("forecast_tests")
    expect(len(tests) == len(misses(range(2005, 2019), False)), f"forecast test table holds all {len(tests)} tests")
    return finish()


if __name__ == "__main__":
    sys.exit(main())
