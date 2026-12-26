import pandas as pd
import numpy as np
LAGS=(1,2,3,24,48,168)

def make_features(series: pd.Series):
    if isinstance(series,pd.DataFrame): series=series['actual']
    y=series.astype(float).rename('actual')
    X=pd.DataFrame(index=y.index)
    idx=y.index
    X['hour']=idx.hour; X['day_of_week']=idx.dayofweek; X['month']=idx.month
    X['day_of_year']=idx.dayofyear; X['is_weekend']=(idx.dayofweek>=5).astype(int)
    for lag in LAGS: X[f'lag_{lag}']=y.shift(lag)
    for window in (24,168):
        shifted=y.shift(1)
        X[f'rolling_mean_{window}']=shifted.rolling(window,min_periods=window).mean()
        X[f'rolling_std_{window}']=shifted.rolling(window,min_periods=window).std()
    return X, y
