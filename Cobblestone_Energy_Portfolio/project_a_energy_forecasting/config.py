from pathlib import Path
ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
ARTIFACTS = ROOT / "artifacts"
REPORTS = ROOT / "reports" / "generated"
OPSD_URL = "https://data.open-power-system-data.org/time_series/2020-10-06/time_series_60min_singleindex.csv"
SERIES = {
    "Germany · Demand": "DE_load_actual_entsoe_transparency",
    "Germany · Wind generation": "DE_wind_generation_actual",
    "Germany · Solar generation": "DE_solar_generation_actual",
}
for folder in (RAW, PROCESSED, ARTIFACTS, REPORTS): folder.mkdir(parents=True, exist_ok=True)
