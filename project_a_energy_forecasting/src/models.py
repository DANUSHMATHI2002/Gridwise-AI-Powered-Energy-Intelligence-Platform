import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor, ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from src.features import make_features

MODELS={
 'HistGradientBoosting': lambda: HistGradientBoostingRegressor(max_iter=180,learning_rate=.07,max_leaf_nodes=25,l2_regularization=1.0,random_state=42),
 'ExtraTrees': lambda: ExtraTreesRegressor(n_estimators=100,min_samples_leaf=3,max_features=.9,n_jobs=-1,random_state=42),
}

def score(y_true,y_pred):
    mae=mean_absolute_error(y_true,y_pred); rmse=float(np.sqrt(mean_squared_error(y_true,y_pred)))
    denom=float(np.abs(y_true).sum()); wape=float(np.abs(y_true-y_pred).sum()/denom*100) if denom else float('nan')
    return {'MAE':float(mae),'RMSE':rmse,'WAPE_pct':wape}

def rolling_backtest(series, initial_days=180, horizon_days=7, step_days=7, max_folds=8):
    X,y=make_features(series); data=X.join(y)
    initial=initial_days*24; horizon=horizon_days*24; step=step_days*24
    if len(data)<initial+horizon: raise ValueError(f'Need at least {initial+horizon} hourly rows; found {len(data)}.')
    rows=[]; predictions=[]; start=initial; fold=0
    while start+horizon<=len(data) and fold<max_folds:
        # Slice on the complete hourly clock first, then discard invalid rows.
        # This preserves exact calendar horizons even when the source has gaps.
        train=data.iloc[:start].dropna(); test=data.iloc[start:start+horizon].dropna()
        if len(train)<1000 or test.empty:
            fold+=1; start+=step; continue
        for name,factory in MODELS.items():
            model=factory(); model.fit(train.drop(columns='actual'),train.actual)
            pred=model.predict(test.drop(columns='actual'))
            rows.append({'fold':fold+1,'model':name,**score(test.actual,pred)})
            predictions.extend({'timestamp':ts,'model':name,'actual':float(a),'forecast':float(p)} for ts,a,p in zip(test.index,test.actual,pred))
        pred=test['lag_168'].to_numpy()
        rows.append({'fold':fold+1,'model':'Seasonal naive · 168h',**score(test.actual,pred)})
        predictions.extend({'timestamp':ts,'model':'Seasonal naive · 168h','actual':float(a),'forecast':float(p)} for ts,a,p in zip(test.index,test.actual,pred))
        fold+=1; start+=step
    return pd.DataFrame(rows),pd.DataFrame(predictions)

def train_latest(series):
    X,y=make_features(series); d=X.join(y).dropna()
    model=MODELS['HistGradientBoosting'](); model.fit(d.drop(columns='actual'),d.actual)
    return model, list(d.drop(columns='actual').columns)
