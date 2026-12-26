# Research and implementation references

## Time-series validation and forecasting

1. scikit-learn, \`TimeSeriesSplit\`: chronological splits, expanding training prefixes, equal-width test periods, and embargo gaps. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
2. sktime, forecasting workflow: explicit relative or absolute forecasting horizons, chronological evaluation, and backtesting of repeated forecast origins. https://www.sktime.org/en/stable/examples/01_forecasting.html
3. Nixtla MLForecast, lag transformations: shifted rolling statistics and lag-derived model inputs. https://nixtla.github.io/mlforecast/docs/how-to-guides/lag_transforms_guide.html
4. Nixtla MLForecast, future exogenous features: dynamic exogenous values must be supplied for future prediction timestamps. https://nixtla.github.io/mlforecast/docs/how-to-guides/transforming_exog.html
5. Nixtla HierarchicalForecast: reconciliation methods for coherent forecasts across aggregate and leaf series. https://github.com/Nixtla/hierarchicalforecast

## Large-data execution

6. Polars, lazy execution: lazy scans, projection/filter optimization, and streaming collection for supported operations. https://docs.pola.rs/user-guide/lazy/execution/
7. Polars, sources and sinks: prefer lazy scan sources when query optimization and batch execution matter. https://docs.pola.rs/user-guide/lazy/sources_sinks/
8. DuckDB, Parquet overview: direct Parquet scans and projection/filter pushdown. https://duckdb.org/docs/stable/data/parquet/overview
9. DuckDB, file-format performance: row-group parallelism and layout considerations for analytical workloads. https://duckdb.org/docs/stable/guides/performance/file_formats

## Model families and experiment tools

10. Ke et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. NeurIPS. https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree
11. Chen and Guestrin (2016). XGBoost: A Scalable Tree Boosting System. KDD. https://doi.org/10.1145/2939672.2939782
12. Akiba et al. (2019). Optuna: A Next-generation Hyperparameter Optimization Framework. KDD. https://doi.org/10.1145/3292500.3330701

## Methodological rules applied in Forecast Update

- Temporal evaluation must preserve ordering. Random shuffling can train on future data and score on earlier periods.
- The evaluation horizon must match the real forecasting task.
- Dynamic exogenous features are valid only when their future values are available at the prediction origin.
- Forecast accuracy must be compared with simple baselines.
- Empirical prediction intervals must not be presented as guaranteed coverage.
- Large-data scan and query capabilities must be distinguished from model training memory requirements.
- Synthetic datasets are software fixtures, not evidence of real-world accuracy.


## Dependency security review

13. GitLab Advisory Database. CVE-2026-92786: LightGBM crafted text models can cause out-of-bounds writes during SHAP prediction. Published 16 September 2026; advisory updated 21 December 2026. https://advisories.gitlab.com/pypi/lightgbm/CVE-2026-92786/
14. OSV. GHSA-fhjh-xqqj-cjf5 / CVE-2026-92786, affected LightGBM versions through 4.7.0. https://osv.dev/vulnerability/GHSA-fhjh-xqqj-cjf5
15. Python Package Index. LightGBM release history, latest published package reviewed: 4.7.0. https://pypi.org/project/lightgbm/
