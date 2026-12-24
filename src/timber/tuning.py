"""Optuna model search using expanding-window folds rather than random splits."""
from __future__ import annotations
from typing import Any
import numpy as np
from timber.validation import expanding_window_folds

def tune_booster(X,y,*,model: str="lightgbm",trials: int=30,seed: int=20261224,
                 n_splits: int=5,test_size: int=90,gap: int=14)->dict[str,Any]:
    if model not in {"lightgbm","xgboost"}: raise ValueError("model must be lightgbm or xgboost")
    if trials<1: raise ValueError("trials must be positive")
    try: import optuna
    except ImportError as exc: raise RuntimeError("Install timber[full] for Optuna search") from exc
    from sklearn.metrics import mean_absolute_error
    folds=expanding_window_folds(len(X),n_splits=n_splits,test_size=test_size,gap=gap,min_train_size=300)
    def objective(trial):
        rate=trial.suggest_float("learning_rate",.01,.15,log=True)
        count=trial.suggest_int("n_estimators",200,1000,step=100)
        if model=="lightgbm":
            from lightgbm import LGBMRegressor
            estimator=LGBMRegressor(learning_rate=rate,n_estimators=count,
                num_leaves=trial.suggest_int("num_leaves",15,63),
                min_child_samples=trial.suggest_int("min_child_samples",10,80),
                reg_lambda=trial.suggest_float("reg_lambda",1e-3,20,log=True),
                random_state=seed,n_jobs=4,verbosity=-1)
        else:
            from xgboost import XGBRegressor
            estimator=XGBRegressor(learning_rate=rate,n_estimators=count,
                max_depth=trial.suggest_int("max_depth",3,10),
                min_child_weight=trial.suggest_float("min_child_weight",1,12),
                subsample=trial.suggest_float("subsample",.65,1),
                colsample_bytree=trial.suggest_float("colsample_bytree",.65,1),
                reg_lambda=trial.suggest_float("reg_lambda",1e-3,20,log=True),
                tree_method="hist",random_state=seed,n_jobs=4)
        scores=[]
        for fold in folds:
            estimator.fit(X.iloc[:fold.train_end],y[:fold.train_end])
            prediction=estimator.predict(X.iloc[fold.test_start:fold.test_end])
            scores.append(mean_absolute_error(y[fold.test_start:fold.test_end],prediction))
        return float(np.mean(scores))
    study=optuna.create_study(direction="minimize",sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(objective,n_trials=trials)
    return {"model":model,"best_value":float(study.best_value),"best_params":study.best_params,
        "trials":len(study.trials),"validation":"expanding_window_with_embargo","holdout_used":False}
