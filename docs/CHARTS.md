# Chart design system

SVG files are editable source artifacts. PNG previews should be generated from the same plotting functions. Use a white background, blue for LightGBM, red for XGBoost, green for validated workflow states, yellow for embargo or caution, charcoal text, and neutral grid lines.

## Interactive benchmark view

The optional Plotly benchmark report includes:
- fold-by-fold MAE for both booster candidates;
- median fit duration by estimator;
- median prediction duration by estimator;
- hover labels with fold and timing values;
- a time-indexed holdout chart with actuals, point forecasts, and a shaded empirical prediction band.

The interactive view is a review aid, not a replacement for the JSON report or raw fold evidence. The interval band is empirical and must be reviewed alongside observed holdout coverage. Chart captions must disclose units, number of folds, data type (synthetic or empirical), and the benchmark source revision.

## Chart review checklist

- [ ] Axes have units and meaningful limits.
- [ ] Fold order is chronological.
- [ ] Both estimators appear on the same visual scale.
- [ ] Missing/undefined metrics are not drawn as zero.
- [ ] The palette does not carry meaning by colour alone.
- [ ] Titles avoid implying that one model is universally superior.
- [ ] Source JSON and report metadata are preserved beside the HTML.
