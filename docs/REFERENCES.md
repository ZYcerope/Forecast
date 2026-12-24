# References

The following publications provide the research basis for selected algorithms and methods. Product documentation is linked separately in the README and asset policy.

1. Ke, G. et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. Advances in Neural Information Processing Systems 30. https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree
2. Chen, T. and Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. https://doi.org/10.1145/2939672.2939782
3. Akiba, T. et al. (2019). Optuna: A Next-generation Hyperparameter Optimization Framework. Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. https://doi.org/10.1145/3292500.3330701
4. Lundberg, S. M. and Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. Advances in Neural Information Processing Systems 30. https://papers.nips.cc/paper/7062-a-unified-approach-to-interpreting-model-predictions
5. Bergstra, J. et al. (2013). Making a Science of Model Search: Hyperparameter Optimization in Hundreds of Dimensions for Vision Architectures. Proceedings of the 30th International Conference on Machine Learning. https://proceedings.mlr.press/v28/bergstra13.html

## Implementation notes

- The LightGBM and XGBoost papers motivate the model baselines; this repository does not claim either model is universally superior.
- Optuna is an optional search backend. Search outcomes are conditional on the dataset, objective, folds, and compute budget.
- SHAP attribution is descriptive model analysis, not causal explanation.
- Expanding-window folds are deliberately chronological. The final holdout is not used during parameter selection.
