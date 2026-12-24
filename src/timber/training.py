"""Shared LightGBM/XGBoost training and expanding-window evaluation."""
from __future__ import annotations
from time import perf_counter
import numpy as np
from .data import make_series, validate_frame
from .features import build_features
from .metrics import regression_metrics
from .validation import expanding_window_folds, chronological_holdout

def evaluate(seed: int = 20261224) -> dict:
    frame = make_series(seed=seed)
    validate_frame(frame)
    x = build_features(frame)
    y = frame["target"].to_numpy()
    boundary,holdout_start=chronological_holdout(len(frame))
    # Validation folds end at the development boundary; the locked holdout is never scored here.
    folds=expanding_window_folds(boundary)
    from lightgbm import LGBMRegressor
    from xgboost import XGBRegressor
    estimators={"lightgbm":LGBMRegressor(n_estimators=700,learning_rate=.03,num_leaves=31,
        min_child_samples=25,reg_lambda=1.0,verbosity=-1,n_jobs=4,random_state=seed),
        "xgboost":XGBRegressor(n_estimators=700,learning_rate=.03,max_depth=6,
        min_child_weight=5,subsample=.85,colsample_bytree=.85,reg_lambda=1.0,
        tree_method="hist",n_jobs=4,random_state=seed)}
    report={"seed":seed,"folds":[],"models":{}}
    for name,prototype in estimators.items():
        fold_metrics = []
        started = perf_counter()
        for fold in folds:
            model=prototype.__class__(**prototype.get_params())
            model.fit(x.iloc[:fold.train_end],y[:fold.train_end])
            pred=model.predict(x.iloc[fold.test_start:fold.test_end])
            fold_metrics.append(regression_metrics(y[fold.test_start:fold.test_end],pred))
        report["models"][name]={"fold_metrics":fold_metrics,
            "mean_mae":float(np.mean([m["mae"] for m in fold_metrics])),
            "fit_evaluation_seconds":perf_counter()-started}
    champion=min(report["models"],key=lambda name:report["models"][name]["mean_mae"])
    final_model=estimators[champion].__class__(**estimators[champion].get_params())
    final_model.fit(x.iloc[:boundary],y[:boundary])
    holdout_prediction=final_model.predict(x.iloc[holdout_start:])
    holdout_metrics=regression_metrics(y[holdout_start:],holdout_prediction)
    report["champion"]=champion
    report["holdout"]={"development_end":boundary,"holdout_start":holdout_start,
        "holdout_rows":len(frame)-holdout_start,"status":"evaluated_once_after_cv_selection",
        "champion":champion,"metrics":holdout_metrics}
    report["folds"]=[f.__dict__ if hasattr(f,"__dict__") else
        {"number":f.number,"train_end":f.train_end,"test_start":f.test_start,"test_end":f.test_end} for f in folds]
    return report
