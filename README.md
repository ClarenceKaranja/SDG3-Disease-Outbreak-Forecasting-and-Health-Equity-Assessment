# Disease Outbreak Forecasting and Health Equity Assessment (SDG 3: Good Health and Well-Being)

## Problem Statement
SDG 3 aims to ensure healthy lives and promote well-being for all. This project forecasts non-communicable disease mortality and analyzes access disparities across demographics.

## Data Source & Ethics Disclaimer
- Source: WHO Global Health Observatory, Non-communicable disease mortality: https://www.who.int/data/gho (Manual export to CSV, e.g., indicator DTHNCDS)
- Ethics: Data is aggregated and public; potential biases include incomplete reporting from low-income regions. No personal data used. Limitations: Data may not reflect recent health crises. Ensure ethical use by addressing biases in analysis.

## Methods Used
- EDA: Pandas for cleaning, Matplotlib/Seaborn for visuals.
- Modeling: ML regression (Random Forest with scikit-learn), network analysis (networkx for transmission graphs), hypothesis testing.
Plain-language: We clean the data, explore patterns, build models to predict or analyze outcomes, and visualize results for clarity.

## Key Findings
- Historical data shows trends in non-communicable disease mortality for multiple countries from 2000 to 2021 ([see mortality_trends.png](results/mortality_trends.png)).
- **Random Forest forecasts** highlight country-specific future mortality trends:
  - [India Forecast](results/mortality_forecast_India.png) – MSE: **162.32**
  - [Angola Forecast](results/mortality_forecast_Angola.png) – MSE: **217.82**
  - [Kenya Forecast](results/mortality_forecast_Kenya.png) – MSE: **689.91**
  - [Nigeria Forecast](results/mortality_forecast_Nigeria.png) – MSE: **138.52**
- **Combined Forecast Visualization:** Comparative view of all four countries, useful for cross-country policy assessment ([mortality_forecast_combined.png](results/mortality_forecast_combined.png)).
- **Plain-language summary:** Non-communicable disease mortality remains high in many regions, with Nigeria and India showing relatively lower prediction errors (better model performance). Kenya’s higher error suggests greater variability or data challenges. These insights can guide policymakers in prioritizing interventions.

![Mortality Trends](results/mortality_trends.png)
![India Forecast](results/mortality_forecast_India.png)
![Angola Forecast](results/mortality_forecast_Angola.png)
![Kenya Forecast](results/mortality_forecast_Kenya.png)
![Nigeria Forecast](results/mortality_forecast_Nigeria.png)
![Combined Forecast](results/mortality_forecast_combined.png)


## How to Reproduce
1. Clone repo: `git clone https://github.com/clarencekaranja/SDG3-Disease-Outbreak-Forecasting-and-Health-Equity-Assessment.git`
2. Install deps: `pip install -r requirements.txt`
3. Download data: Follow links in data/data_sources.md
4. Run notebook: `jupyter notebook notebooks/main.ipynb`
5. Optional: Run dashboard: `streamlit run src/app.py`

## Future Improvements
- Integrate real-time API data for updates.
- Add multilingual support in documentation.
- Explore extensions like incorporating user-contributed data via PRs.
- Enhance bias mitigation with advanced fairness libraries.