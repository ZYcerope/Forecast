#include "timber/kernel.hpp"

#include <cassert>
#include <cmath>
#include <stdexcept>

int main() {
    const auto fold_plan = timber::folds(2184, 8, 90, 14, 540);
    assert(fold_plan.size() == 8);
    assert(fold_plan.front().test_start - fold_plan.front().train_end == 14);

    const auto result = timber::metrics({10.0, 20.0, 0.0}, {12.0, 18.0, 5.0});
    assert(std::abs(result.mae - 3.0) < 1e-9);
    assert(result.mape_rows == 2);
    assert(result.wape_pct.has_value());
    assert(std::abs(result.wape_pct.value() - 30.0) < 1e-9);
    assert(result.smape_rows == 3);
    assert(result.smape_pct.has_value());

    const auto zero = timber::metrics({0.0, 0.0}, {0.0, 0.0});
    assert(!zero.mape_pct.has_value());
    assert(!zero.wape_pct.has_value());
    assert(!zero.smape_pct.has_value());

    bool rejected = false;
    try {
        (void)timber::metrics({1.0}, {1.0}, NAN);
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);
}
