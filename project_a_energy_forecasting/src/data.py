from pathlib import Path
import requests
import pandas as pd
from config import OPSD_URL, RAW, SERIES

class DataUnavailable(RuntimeError): pass

def download_opsd(force=False):
    target = RAW / "opsd_time_series.csv"
    if target.exists() and target.stat().st_size > 100_000 and not force:
        return target
    tmp = target.with_suffix('.csv.part')
    try:
        with requests.get(OPSD_URL, stream=True, timeout=(15, 120)) as r:
            r.raise_for_status()
            with tmp.open('wb') as f:
                for chunk in r.iter_content(1024 * 1024):
                    if chunk: f.write(chunk)
        if tmp.stat().st_size < 100_000: raise DataUnavailable('Downloaded file is unexpectedly small.')
        tmp.replace(target)
        return target
    except Exception as exc:
        tmp.unlink(missing_ok=True)
        raise DataUnavailable(f"Could not download OPSD data. Check internet access and source availability. Details: {exc}") from exc

def load_series(path, label):
    col = SERIES[label]
    try: frame = pd.read_csv(path, usecols=['utc_timestamp', col])
    except Exception as exc: raise DataUnavailable(f"Required series '{col}' is absent in this OPSD release: {exc}") from exc
    frame['utc_timestamp'] = pd.to_datetime(frame['utc_timestamp'], utc=True, errors='coerce')
    frame[col] = pd.to_numeric(frame[col], errors='coerce')
    frame = frame.dropna().drop_duplicates('utc_timestamp').sort_values('utc_timestamp')
    frame = frame.loc[frame[col] >= 0].set_index('utc_timestamp')
    frame = frame.rename(columns={col:'actual'}).asfreq('h')
    # Preserve the complete hourly index. Missing target hours remain NaN so lag
    # features cannot silently jump across gaps or pretend an older value is t-1.
    if len(frame) < 24 * 180: raise DataUnavailable('Not enough hourly observations for the configured rolling backtest.')
    frame.index.name='timestamp'
    return frame
