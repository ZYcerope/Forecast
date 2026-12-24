use rayon::prelude::*;
use thiserror::Error;

#[derive(Debug, Error, PartialEq)]
pub enum Error {
    #[error("invalid split")]
    Split,
    #[error("invalid metric inputs")]
    Metric,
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
    let first = rows
        .checked_sub(splits.checked_mul(width).ok_or(Error::Split)?)
        .ok_or(Error::Split)?;
    if first < gap || first - gap < min_train {
        return Err(Error::Split);
    }
    Ok((0..splits)
        .map(|index| {
            let start = first + index * width;
            Fold {
                number: index + 1,
                train_end: start - gap,
                test_start: start,
                test_end: start + width,
            }
        })
        .collect())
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

pub fn metrics(actual: &[f64], predicted: &[f64], epsilon: f64) -> Result<Metrics, Error> {
    if actual.is_empty()
        || actual.len() != predicted.len()
        || !epsilon.is_finite()
        || epsilon < 0.0
        || actual.iter().chain(predicted).any(|value| !value.is_finite())
    {
        return Err(Error::Metric);
    }

    let (
        absolute_sum,
        squared_sum,
        percentage_sum,
        percentage_rows,
        actual_sum,
        symmetric_sum,
        symmetric_rows,
    ) = actual
        .par_iter()
        .zip(predicted.par_iter())
        .map(|(truth, prediction)| {
            let error = truth - prediction;
            let absolute_error = error.abs();
            let absolute_truth = truth.abs();
            let absolute_prediction = prediction.abs();
            let mape_included = absolute_truth > epsilon;
            let symmetric_denominator = absolute_truth + absolute_prediction;
            let smape_included = symmetric_denominator > epsilon;
            (
                absolute_error,
                error * error,
                if mape_included {
                    absolute_error / absolute_truth
                } else {
                    0.0
                },
                if mape_included { 1usize } else { 0usize },
                absolute_truth,
                if smape_included {
                    2.0 * absolute_error / symmetric_denominator
                } else {
                    0.0
                },
                if smape_included { 1usize } else { 0usize },
            )
        })
        .reduce(
            || (0.0, 0.0, 0.0, 0usize, 0.0, 0.0, 0usize),
            |left, right| (
                left.0 + right.0,
                left.1 + right.1,
                left.2 + right.2,
                left.3 + right.3,
                left.4 + right.4,
                left.5 + right.5,
                left.6 + right.6,
            ),
        );

    let count = actual.len() as f64;
    let mape_pct =
        (percentage_rows > 0).then_some(100.0 * percentage_sum / percentage_rows as f64);
    let wape_pct = (actual_sum > epsilon).then_some(100.0 * absolute_sum / actual_sum);
    let smape_pct =
        (symmetric_rows > 0).then_some(200.0 * symmetric_sum / symmetric_rows as f64);

    Ok(Metrics {
        mae: absolute_sum / count,
        rmse: (squared_sum / count).sqrt(),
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
    fn fold_gap_is_preserved() {
        let result = folds(2184, 8, 90, 14, 540).unwrap();
        assert_eq!(result.len(), 8);
        assert_eq!(result[0].test_start - result[0].train_end, 14);
    }

    #[test]
    fn metrics_share_percentage_denominator_policy() {
        let result = metrics(&[10.0, 20.0, 0.0], &[12.0, 18.0, 5.0], 1e-8).unwrap();
        assert!((result.mae - 3.0).abs() < 1e-9);
        assert_eq!(result.mape_rows, 2);
        assert_eq!(result.wape_pct, Some(30.0));
        assert_eq!(result.smape_rows, 3);
        assert!(result.smape_pct.is_some());
    }

    #[test]
    fn zero_denominators_are_undefined() {
        let result = metrics(&[0.0, 0.0], &[0.0, 0.0], 1e-8).unwrap();
        assert_eq!(result.mape_pct, None);
        assert_eq!(result.wape_pct, None);
        assert_eq!(result.smape_pct, None);
    }

    #[test]
    fn invalid_epsilon_is_rejected() {
        assert_eq!(metrics(&[1.0], &[1.0], f64::NAN), Err(Error::Metric));
        assert_eq!(metrics(&[1.0], &[1.0], f64::INFINITY), Err(Error::Metric));
    }
}
