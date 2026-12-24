#include "timber/kernel.hpp"

#include <cassert>
#include <cmath>
#include <limits>
#include <stdexcept>

int main() {
    const auto fold_result = timber::folds(2184, 8, 90, 14, 540);
    assert(fold_result.size() == 8);
    assert(fold_result.front().test_start - fold_result.front().train_end == 14);
    assert(fold_result.back().test_end == 2184);

    const auto metric_result = timber::metrics({10, 20, 0}, {12, 18, 5});
    assert(std::abs(metric_result.mae - 3.0) < 1e-9);
    assert(std::abs(metric_result.rmse - std::sqrt(11.0)) < 1e-9);
    assert(metric_result.mape_rows == 2);
    assert(metric_result.mape.has_value());
    assert(std::abs(*metric_result.mape - 15.0) < 1e-9);

    bool rejected = false;
    try {
        (void)timber::metrics({1.0}, {1.0}, std::numeric_limits<double>::quiet_NaN());
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);

    rejected = false;
    try {
        (void)timber::metrics({1.0}, {std::numeric_limits<double>::infinity()});
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);

    rejected = false;
    try {
        (void)timber::metrics({1e308}, {-1e308});
    } catch (const std::overflow_error&) {
        rejected = true;
    }
    assert(rejected);

    rejected = false;
    try {
        (void)timber::folds(100, 2, 10, 0, 90);
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);
}
