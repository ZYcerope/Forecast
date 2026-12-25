#include <forecast_update/kernel.hpp>

#include <cmath>
#include <vector>

int main() {
    const auto split_plan = forecast_update::folds(100, 2, 10, 5, 10);
    if (split_plan.size() != 2 || split_plan.front().test_start != 80) {
        return 1;
    }

    const std::vector<double> actual{10.0, 20.0};
    const std::vector<double> predicted{12.0, 18.0};
    const auto score = forecast_update::metrics(actual, predicted);
    return std::abs(score.mae - 2.0) > 1e-12 ? 2 : 0;
}
