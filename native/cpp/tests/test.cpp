#include "forecast_update/kernel.hpp"

#include <cassert>
#include <cmath>
#include <limits>
#include <stdexcept>

int main() {
    const auto plan = forecast_update::folds(2184, 8, 90, 14, 540);
    assert(plan.size() == 8);
    assert(plan.front().test_start - plan.front().train_end == 14);
    assert(plan.back().test_end == 2184);

    const auto value = forecast_update::metrics(
        {10.0, 20.0, 0.0}, {12.0, 18.0, 5.0}
    );
    assert(std::abs(value.mae - 3.0) < 1e-9);
    assert(value.mape_rows == 2);
    assert(value.wape_pct && std::abs(*value.wape_pct - 30.0) < 1e-9);
    assert(value.smape_pct && value.smape_rows == 3);

    const auto zeros = forecast_update::metrics({0.0, 0.0}, {0.0, 0.0});
    assert(!zeros.mape_pct && !zeros.wape_pct && !zeros.smape_pct);

    bool rejected = false;
    try {
        (void)forecast_update::metrics(
            {1.0}, {1.0}, std::numeric_limits<double>::quiet_NaN()
        );
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);

    rejected = false;
    try {
        (void)forecast_update::metrics({1e308}, {-1e308});
    } catch (const std::overflow_error&) {
        rejected = true;
    }
    assert(rejected);
}
