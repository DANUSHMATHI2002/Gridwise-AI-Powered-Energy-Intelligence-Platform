import argparse
import json
import joblib
import pandas as pd
from config import ARTIFACTS, REPORTS, PROCESSED, SERIES
from src.data import download_opsd,load_series
from src.models import rolling_backtest,train_latest

def main():
    p=argparse.ArgumentParser(description='Reproducible European energy forecasting pipeline')
    p.add_argument('--series',choices=list(SERIES),default='Germany · Demand'); p.add_argument('--force-download',action='store_true')
    args=p.parse_args(); source=download_opsd(args.force_download); series=load_series(source,args.series)
    slug=args.series.split('·')[-1].strip().lower().replace(' ','_')
    series.to_csv(PROCESSED/f'{slug}.csv')
    metrics,preds=rolling_backtest(series)
    metrics.to_csv(REPORTS/f'{slug}_backtest_metrics.csv',index=False); preds.to_csv(REPORTS/f'{slug}_backtest_predictions.csv',index=False)
    model,features=train_latest(series); joblib.dump({'model':model,'features':features,'series':args.series},ARTIFACTS/f'{slug}_model.joblib')
    summary=metrics.groupby('model')[['MAE','RMSE','WAPE_pct']].mean().sort_values('WAPE_pct')
    summary.to_csv(REPORTS/f'{slug}_model_comparison.csv')
    (REPORTS/f'{slug}_run_metadata.json').write_text(json.dumps({'series':args.series,'rows':len(series),'start':str(series.index.min()),'end':str(series.index.max()),'folds':int(metrics.fold.nunique()),'method':'expanding-window chronological validation'},indent=2))
    print(summary.to_string()); print(f'Outputs written to {REPORTS}')
if __name__=='__main__': main()
