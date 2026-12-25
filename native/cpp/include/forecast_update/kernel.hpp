#pragma once

#include <cstddef>
#include <optional>
#include <span>
#include <vector>

namespace forecast_update {

struct Fold {
    std::size_t number;
    std::size_t train_end;
    std::size_t test_start;
    std::size_t test_end;
};

struct Metrics {
    double mae;
    double rmse;
    std::optional<double> mape_pct;
    std::size_t mape_rows;
    std::optional<double> wape_pct;
    std::optional<double> smape_pct;
    std::size_t smape_rows;
};

std::vector<Fold> folds(
    std::size_t rows,
    std::size_t splits,
    std::size_t width,
    std::size_t gap,
    std::size_t min_train
);

Metrics metrics(
    std::span<const double> actual,
    std::span<const double> predicted,
    double epsilon = 1e-8
);

}  // namespace forecast_update
