# SDG 3: Which countries save more children than their health spending suggests?

An interactive dashboard on child deaths, health spending, malaria and tuberculosis, with a tested outlook to 2030. Part of a series with one project for each Sustainable Development Goal.

**Finding.** Fewer children die where more is spent on health, but 61 of the 66 countries above the UN target for child deaths are on course to miss it in 2030, Kenya included.

![Two charts. Left: across 191 countries, higher health spending goes with fewer child deaths, with Sri Lanka well below the line and the United States above it. Right: Kenya's child deaths fall from 1990 to 2024, and the outlook for 2030 stays above the target of 25.](results/spending_and_outlook.png)

## Open the dashboard

Download the project and open `dashboard/index.html` in a browser. It needs no server and no internet connection. You can:

- guess how many of 1,000 Kenyan children die before the age of five, then check
- see which countries do better or worse than their health spending suggests
- follow child deaths, malaria and tuberculosis in any country
- see where child deaths are likely to be in 2030, with the uncertainty

## Problem

SDG 3 aims to end preventable child deaths by 2030, with a target of 25 or fewer deaths per 1,000 births. This project asks how far health spending explains the differences between countries, and who is on course.

## Key findings

- Differences in health spending line up with 77% of the differences in child deaths between 191 countries in 2023, on a logarithmic scale.
- Sri Lanka's rate is about a quarter of what its spending would suggest. The United States' rate is 2.8 times what its spending would suggest. Kenya is close to the line.
- Kenya's rate fell from 95 per 1,000 in 2000 to 39 in 2024. On its ten-year trend it would reach about 34 in 2030, most likely between 32 and 43. The target is 25.
- World malaria incidence rose from 59 to 64 cases per 1,000 people at risk between 2015 and 2024.

## Data and ethics

| Series | World Bank code | Original source |
|---|---|---|
| Deaths before age five per 1,000 births | `SH.DYN.MORT` | UN Inter-agency Group for Child Mortality Estimation |
| Health spending per person, international dollars | `SH.XPD.CHEX.PP.CD` | WHO |
| Malaria cases per 1,000 people at risk | `SH.MLR.INCD.P3` | WHO |
| Tuberculosis cases per 100,000 people | `SH.TBS.INCD` | WHO |

Licence: CC BY 4.0, as stated in the World Bank's record for each series. Download date, web address and checksum for each file are in [`data/sources.json`](data/sources.json).

The data are national and regional totals, with no personal information. Limits to keep in mind:

- Most figures are modelled estimates. Many countries do not register every birth and death.
- In countries at war, such as Sudan and Syria, both spending and deaths are very uncertain.
- Spending and survival go together, but that does not prove one causes the other.

## Methods

1. **Spending and survival.** A straight line fitted to the logarithms of spending and child deaths. Each country's ratio is its actual rate divided by the rate on the line.
2. **Outlook to 2030.** Each country's average yearly change over the past ten years, carried forward six years.
3. **Does the outlook deserve trust?** From each year between 2005 and 2018, the same method was used with earlier data only, then compared with what happened six years later. In countries above the target, it missed by 8.3 deaths per 1,000 on average in the recent tests (2012 to 2018), against 11.9 for assuming no change. Results are in [`results/forecast_scores.csv`](results/forecast_scores.csv).
4. **Uncertainty.** The range is the middle 80% of those past misses. A range set on the earlier tests (2005 to 2011) held 82% of the later outcomes.

The child death estimates are smoothed and revised each year, and the test uses today's revised figures. Both make the method look better than it would have at the time.

## Reproduce it

Python 3.13.

```
pip install -r requirements.txt
python src/build.py
python src/check.py
```

`build.py` rebuilds every table and the dashboard data from the files in `data/raw`. `check.py` recalculates the published figures with separate code and confirms they match. To refresh the data, run `python src/download_data.py` first; newer files will change the results. [`notebooks/main.ipynb`](notebooks/main.ipynb) walks through the analysis.

## What changed from the first version (August 2025)

The first version used a random forest with the year as its only input, which cannot continue a trend beyond the years it has seen, and it tested on randomly chosen years instead of later ones. It also described a network analysis that was not in the code. All of that is gone. The topic has moved from non-communicable diseases to child deaths, where the data can answer the question.

The repository name mentions outbreak forecasting. This project does not forecast outbreaks: yearly national data cannot support that.

## Future improvements

- Add clean water, schooling and vaccination, to see what explains the countries that beat the line.
- Repeat the test with the estimates as first published.

Author: Clarence Karanja
