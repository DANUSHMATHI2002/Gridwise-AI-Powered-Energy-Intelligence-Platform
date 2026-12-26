# AETHER — European Energy Intelligence & Forecasting

A production-oriented research platform for hourly power-system analytics. It combines a reproducible data pipeline, leakage-aware feature engineering, multiple forecasting models, chronological backtesting, downloadable evaluation outputs and a dark Streamlit terminal.

## Product capabilities
- OPSD hourly observations for German demand, wind and solar generation.
- Validated UTC timestamps, duplicate removal, numeric checks and explicit missing-data handling.
- Calendar, lag and trailing-window features. Every target-derived feature uses information available before the prediction timestamp.
- Model comparison: seasonal-naive 168-hour baseline, HistGradientBoosting and ExtraTrees.
- Expanding-window chronological evaluation; MAE, RMSE and WAPE.
- Saved model artifact, fold-level scores, out-of-sample predictions and run metadata.
- Interactive dark dashboard, date filters, model inspection and CSV export.

## Quick start
Python 3.10–3.12 recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python run_pipeline.py --series "Germany · Demand"
streamlit run dashboard.py
```

Choose another target with `--series "Germany · Wind generation"` or `--series "Germany · Solar generation"`. First run downloads the OPSD CSV; the dataset is cached in `data/raw/` and is not committed. The source release is historical, not live.

## Model design
The baseline repeats the value from the same hour in the previous week. ML models learn from calendar signals, lags (1, 2, 3, 24, 48, 168h) and trailing 24/168h statistics. Evaluation uses expanding chronological folds and never random-shuffles time. The default backtest tests one-hour-ahead predictions with observed history available at each timestamp; it is not a day-ahead bidding forecast.

## Data provenance
Open Power System Data, Time series release 2020-10-06: https://data.open-power-system-data.org/time_series/2020-10-06/time_series_60min_singleindex.csv. Project: https://open-power-system-data.org/. Review release metadata and underlying provider terms before redistributing data. Attribute OPSD and source providers; do not assume every upstream field has identical licence terms.

## Quality and limitations
Run `pytest -q`. Check `reports/generated/` for run metadata and real fold scores. No benchmark values are pre-filled. Historical data can contain gaps and may not represent current market structure. Before operational use, add archived forecast-vintage weather, day-ahead horizons, holidays, outages, interconnector flows, fuel/carbon prices, prediction intervals, drift monitoring, scheduled retraining, alerting and access controls. This is not a trading or dispatch system.

## Architecture
`src/data.py` → `src/features.py` → `src/models.py` → `run_pipeline.py` → `dashboard.py`. Pipeline outputs are stored separately from source data and code. See `docs/` for assumptions and deployment notes.
