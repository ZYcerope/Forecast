#include "forecast_update/kernel.hpp"

#include <array>
#include <cassert>
#include <cmath>
#include <limits>
#include <stdexcept>

int main() {
    const auto plan = forecast_update::folds(2184, 8, 90, 14, 540);
    assert(plan.size() == 8);
    assert(plan.front().test_start - plan.front().train_end == 14);
    assert(plan.back().test_end == 2184);

    const std::array<double, 3> actual{10.0, 20.0, 0.0};
    const std::array<double, 3> predicted{12.0, 18.0, 5.0};
    const auto value = forecast_update::metrics(actual, predicted);
    assert(std::abs(value.mae - 3.0) < 1e-9);
    assert(value.mape_rows == 2);
    assert(value.wape_pct && std::abs(*value.wape_pct - 30.0) < 1e-9);
    assert(value.smape_pct && value.smape_rows == 3);

    const std::array<double, 2> zero_actual{0.0, 0.0};
    const auto zeros = forecast_update::metrics(zero_actual, zero_actual);
    assert(!zeros.mape_pct && !zeros.wape_pct && !zeros.smape_pct);

    bool rejected = false;
    const std::array<double, 1> one{1.0};
    try {
        (void)forecast_update::metrics(
            one, one, std::numeric_limits<double>::quiet_NaN()
        );
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);

    rejected = false;
    const std::array<double, 1> high_actual{1e308};
    const std::array<double, 1> low_prediction{-1e308};
    try {
        (void)forecast_update::metrics(high_actual, low_prediction);
    } catch (const std::overflow_error&) {
        rejected = true;
    }
    assert(rejected);
}
