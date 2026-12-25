use rayon::prelude::*;
use thiserror::Error;

#[derive(Debug, Error, PartialEq)]
pub enum Error {
    #[error("invalid split")]
    Split,
    #[error("invalid metric inputs")]
    Metric,
    #[error("numeric arithmetic overflowed")]
    Overflow,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Fold {
    pub number: usize,
    pub train_end: usize,
    pub test_start: usize,
    pub test_end: usize,
}

pub fn folds(
    rows: usize,
    splits: usize,
    width: usize,
    gap: usize,
    min_train: usize,
) -> Result<Vec<Fold>, Error> {
    if splits < 2 || width == 0 || min_train == 0 {
        return Err(Error::Split);
    }

    let validation = splits.checked_mul(width).ok_or(Error::Split)?;
    let first = rows.checked_sub(validation).ok_or(Error::Split)?;
    if first < gap || first - gap < min_train {
        return Err(Error::Split);
    }

    (0..splits)
        .map(|index| {
            let offset = index.checked_mul(width).ok_or(Error::Split)?;
            let start = first.checked_add(offset).ok_or(Error::Split)?;
            let end = start.checked_add(width).ok_or(Error::Split)?;
            let train_end = start.checked_sub(gap).ok_or(Error::Split)?;
            let number = index.checked_add(1).ok_or(Error::Split)?;
            Ok(Fold {
                number,
                train_end,
                test_start: start,
                test_end: end,
            })
        })
        .collect()
}

#[derive(Debug, Clone, PartialEq)]
pub struct Metrics {
    pub mae: f64,
    pub rmse: f64,
    pub mape_pct: Option<f64>,
    pub mape_rows: usize,
    pub wape_pct: Option<f64>,
    pub smape_pct: Option<f64>,
    pub smape_rows: usize,
}

type MetricAccumulator = (f64, f64, f64, usize, f64, f64, usize);

pub fn metrics(actual: &[f64], predicted: &[f64], epsilon: f64) -> Result<Metrics, Error> {
    if actual.is_empty()
        || actual.len() != predicted.len()
        || !epsilon.is_finite()
        || epsilon < 0.0
        || actual
            .iter()
            .chain(predicted.iter())
            .any(|value| !value.is_finite())
    {
        return Err(Error::Metric);
    }

    let totals: MetricAccumulator = actual
        .par_iter()
        .zip(predicted.par_iter())
        .map(|(truth, prediction)| {
            let error = truth - prediction;
            let absolute_error = error.abs();
            let absolute_truth = truth.abs();
            let denominator = absolute_truth + prediction.abs();

            (
                absolute_error,
                error * error,
                if absolute_truth > epsilon {
                    absolute_error / absolute_truth
                } else {
                    0.0
                },
                if absolute_truth > epsilon { 1 } else { 0 },
                absolute_truth,
                if denominator > epsilon {
                    2.0 * absolute_error / denominator
                } else {
                    0.0
                },
                if denominator > epsilon { 1 } else { 0 },
            )
        })
        .reduce(
            || (0.0, 0.0, 0.0, 0, 0.0, 0.0, 0),
            |left, right| {
                (
                    left.0 + right.0,
                    left.1 + right.1,
                    left.2 + right.2,
                    left.3 + right.3,
                    left.4 + right.4,
                    left.5 + right.5,
                    left.6 + right.6,
                )
            },
        );

    let (
        absolute_sum,
        squared_sum,
        percentage_sum,
        percentage_rows,
        target_sum,
        symmetric_sum,
        symmetric_rows,
    ) = totals;

    if [
        absolute_sum,
        squared_sum,
        percentage_sum,
        target_sum,
        symmetric_sum,
    ]
    .iter()
    .any(|value| !value.is_finite())
    {
        return Err(Error::Overflow);
    }

    let count = actual.len() as f64;
    let mae = absolute_sum / count;
    let rmse = (squared_sum / count).sqrt();
    let mape_pct =
        (percentage_rows > 0).then_some(100.0 * percentage_sum / percentage_rows as f64);
    let wape_pct = (target_sum > epsilon).then_some(100.0 * absolute_sum / target_sum);
    let smape_pct =
        (symmetric_rows > 0).then_some(100.0 * symmetric_sum / symmetric_rows as f64);

    if !mae.is_finite()
        || !rmse.is_finite()
        || mape_pct.is_some_and(|value| !value.is_finite())
        || wape_pct.is_some_and(|value| !value.is_finite())
        || smape_pct.is_some_and(|value| !value.is_finite())
    {
        return Err(Error::Overflow);
    }

    Ok(Metrics {
        mae,
        rmse,
        mape_pct,
        mape_rows: percentage_rows,
        wape_pct,
        smape_pct,
        smape_rows: symmetric_rows,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn chronological_boundaries() {
        let result = folds(2184, 8, 90, 14, 540).unwrap();
        assert_eq!(result.len(), 8);
        assert_eq!(result[0].test_start - result[0].train_end, 14);
        assert_eq!(result.last().unwrap().test_end, 2184);
    }

    #[test]
    fn zero_denominators_are_missing() {
        let result = metrics(&[0.0, 0.0], &[0.0, 0.0], 1e-8).unwrap();
        assert_eq!(result.mape_pct, None);
        assert_eq!(result.wape_pct, None);
        assert_eq!(result.smape_pct, None);
    }

    #[test]
    fn invalid_and_overflowing_values_fail() {
        assert_eq!(metrics(&[1.0], &[1.0], f64::NAN), Err(Error::Metric));
        assert_eq!(
            metrics(&[1e308], &[-1e308], 1e-8),
            Err(Error::Overflow)
        );
    }

    #[test]
    fn invalid_fold_arithmetic_fails_without_wrapping() {
        assert_eq!(folds(usize::MAX, usize::MAX, 2, 0, 1), Err(Error::Split));
    }
}
