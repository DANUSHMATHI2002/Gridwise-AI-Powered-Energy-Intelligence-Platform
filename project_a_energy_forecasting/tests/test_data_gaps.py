import pandas as pd
from src.data import load_series

def test_missing_hour_is_preserved_for_lag_safety(tmp_path):
    idx=pd.date_range('2020-01-01',periods=181*24,freq='h',tz='UTC')
    values=pd.Series(1000.0,index=idx)
    values.iloc[200]=float('nan')
    path=tmp_path/'opsd.csv'
    pd.DataFrame({'utc_timestamp':idx.astype(str),'DE_load_actual_entsoe_transparency':values.values}).to_csv(path,index=False)
    result=load_series(path,'Germany · Demand')
    assert len(result)==len(idx)
    assert pd.isna(result.iloc[200].actual)
    assert result.index[201]-result.index[200]==pd.Timedelta(hours=1)
