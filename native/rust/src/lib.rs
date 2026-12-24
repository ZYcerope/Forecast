use thiserror::Error;

#[derive(Debug, Error, PartialEq)]
pub enum Error {
    #[error("invalid split")]
    Split,
    #[error("invalid metric inputs")]
    Metric,
    #[error("metric arithmetic overflowed")]
    Overflow,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Fold {
    pub number: usize,
    pub train_end: usize,
    pub test_start: usize,
    pub test_end: usize,
}

/// Build zero-based, end-exclusive expanding-window folds.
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
    let validation_rows = splits.checked_mul(width).ok_or(Error::Split)?;
    let first_test_start = rows.checked_sub(validation_rows).ok_or(Error::Split)?;
    let first_train_end = first_test_start.checked_sub(gap).ok_or(Error::Split)?;
    if first_train_end < min_train {
        return Err(Error::Split);
    }

    (0..splits)
        .map(|index| {
            let offset = index.checked_mul(width).ok_or(Error::Split)?;
            let test_start = first_test_start.checked_add(offset).ok_or(Error::Split)?;
            let test_end = test_start.checked_add(width).ok_or(Error::Split)?;
            let train_end = test_start.checked_sub(gap).ok_or(Error::Split)?;
            Ok(Fold {
                number: index + 1,
                train_end,
                test_start,
                test_end,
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
}

/// Calculate the shared Python/C++/Julia metric contract.
/// MAPE excludes rows whose absolute target is less than or equal to epsilon.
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

    let mut absolute_sum = 0.0;
    let mut squared_sum = 0.0;
    let mut percentage_sum = 0.0;
    let mut included_rows = 0usize;

    for (observed, estimate) in actual.iter().zip(predicted.iter()) {
        let error = observed - estimate;
        if !error.is_finite() {
            return Err(Error::Overflow);
        }
        absolute_sum += error.abs();
        squared_sum += error * error;
        if !absolute_sum.is_finite() || !squared_sum.is_finite() {
            return Err(Error::Overflow);
        }
        if observed.abs() > epsilon {
            percentage_sum += (error / observed).abs();
            included_rows += 1;
            if !percentage_sum.is_finite() {
                return Err(Error::Overflow);
            }
        }
    }

    let count = actual.len() as f64;
    let mae = absolute_sum / count;
    let rmse = (squared_sum / count).sqrt();
    let mape_pct = if included_rows > 0 {
        Some(100.0 * percentage_sum / included_rows as f64)
    } else {
        None
    };
    if !mae.is_finite() || !rmse.is_finite() || mape_pct.is_some_and(|v| !v.is_finite()) {
        return Err(Error::Overflow);
    }

    Ok(Metrics {
        mae,
        rmse,
        mape_pct,
        mape_rows: included_rows,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn fold_gap_and_terminal_boundary() {
        let result = folds(2184, 8, 90, 14, 540).unwrap();
        assert_eq!(result.len(), 8);
        assert_eq!(result[0].test_start - result[0].train_end, 14);
        assert_eq!(result.last().unwrap().test_end, 2184);
    }

    #[test]
    fn metric_values_and_zero_target_policy() {
        let result = metrics(&[10.0, 20.0, 0.0], &[12.0, 18.0, 5.0], 1e-8).unwrap();
        assert!((result.mae - 3.0).abs() < 1e-9);
        assert!((result.rmse - 11.0_f64.sqrt()).abs() < 1e-9);
        assert_eq!(result.mape_rows, 2);
        assert_eq!(result.mape_pct, Some(15.0));
    }

    #[test]
    fn invalid_epsilon_and_non_finite_values_are_rejected() {
        assert_eq!(metrics(&[1.0], &[1.0], f64::NAN), Err(Error::Metric));
        assert_eq!(metrics(&[1.0], &[f64::INFINITY], 1e-8), Err(Error::Metric));
        assert_eq!(metrics(&[1.0], &[1.0], f64::INFINITY), Err(Error::Metric));
        assert_eq!(metrics(&[1.0], &[1.0], -1.0), Err(Error::Metric));
    }

    #[test]
    fn metric_overflow_is_reported() {
        assert_eq!(metrics(&[1e308], &[-1e308], 1e-8), Err(Error::Overflow));
    }

    #[test]
    fn invalid_temporal_boundaries_are_rejected() {
        assert_eq!(folds(100, 0, 10, 0, 10), Err(Error::Split));
        assert_eq!(folds(100, 2, 10, 0, 90), Err(Error::Split));
        assert_eq!(folds(10, 8, 10, 0, 1), Err(Error::Split));
        assert_eq!(folds(usize::MAX, usize::MAX, 2, 0, 1), Err(Error::Split));
    }
}
