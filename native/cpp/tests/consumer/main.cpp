#include <timber/kernel.hpp>

#include <cmath>
#include <vector>

int main() {
    const auto split_plan = timber::folds(100, 2, 10, 5, 10);
    if (split_plan.size() != 2 || split_plan.front().test_start != 80) {
        return 1;
    }

    const auto score = timber::metrics(
        std::vector<double>{10.0, 20.0},
        std::vector<double>{12.0, 18.0}
    );
    if (std::abs(score.mae - 2.0) > 1e-12) {
        return 2;
    }
    return 0;
}
