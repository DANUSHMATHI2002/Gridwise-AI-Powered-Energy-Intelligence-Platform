import pandas as pd
from src.features import make_features

def test_lag_and_rolling_are_past_only():
    idx=pd.date_range('2024-01-01',periods=240,freq='h',tz='UTC'); s=pd.Series(range(240),index=idx,dtype=float)
    X,y=make_features(s)
    assert X.loc[idx[200],'lag_1']==199
    assert X.loc[idx[200],'rolling_mean_24']==187.5
