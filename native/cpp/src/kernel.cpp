#include "timber/kernel.hpp"

#include <cmath>
#include <stdexcept>

namespace timber {

std::vector<Fold> folds(
    std::size_t rows,
    std::size_t split_count,
    std::size_t width,
    std::size_t gap,
    std::size_t min_train
) {
    if (split_count < 2 || width == 0 || split_count > rows / width) {
        throw std::invalid_argument("invalid fold configuration");
    }
    const auto validation_rows = split_count * width;
    const auto first_test_start = rows - validation_rows;
    if (first_test_start < gap || first_test_start - gap < min_train) {
        throw std::invalid_argument("insufficient rows for requested folds");
    }

    std::vector<Fold> result;
    result.reserve(split_count);
    for (std::size_t index = 0; index < split_count; ++index) {
        const auto test_start = first_test_start + index * width;
        result.push_back({
            index + 1,
            test_start - gap,
            test_start,
            test_start + width,
        });
    }
    return result;
}

Metrics metrics(
    const std::vector<double>& actual,
    const std::vector<double>& predicted,
    double epsilon
) {
    if (actual.empty() || actual.size() != predicted.size()
        || !std::isfinite(epsilon) || epsilon < 0.0) {
        throw std::invalid_argument("invalid metric input");
    }

    double absolute_error = 0.0;
    double squared_error = 0.0;
    double percentage_error = 0.0;
    std::size_t included_rows = 0;

    for (std::size_t index = 0; index < actual.size(); ++index) {
        const auto observed = actual[index];
        const auto estimate = predicted[index];
        if (!std::isfinite(observed) || !std::isfinite(estimate)) {
            throw std::invalid_argument("metric inputs must be finite");
        }
        const auto error = observed - estimate;
        if (!std::isfinite(error)) {
            throw std::overflow_error("metric difference overflowed");
        }

        absolute_error += std::abs(error);
        squared_error += error * error;
        if (!std::isfinite(absolute_error) || !std::isfinite(squared_error)) {
            throw std::overflow_error("metric accumulation overflowed");
        }
        if (std::abs(observed) > epsilon) {
            percentage_error += std::abs(error / observed);
            ++included_rows;
            if (!std::isfinite(percentage_error)) {
                throw std::overflow_error("MAPE accumulation overflowed");
            }
        }
    }

    const auto count = static_cast<double>(actual.size());
    const auto mae = absolute_error / count;
    const auto rmse = std::sqrt(squared_error / count);
    const auto mape = included_rows > 0
        ? std::optional<double>(100.0 * percentage_error / static_cast<double>(included_rows))
        : std::nullopt;
    if (!std::isfinite(mae) || !std::isfinite(rmse)
        || (mape.has_value() && !std::isfinite(*mape))) {
        throw std::overflow_error("metric result overflowed");
    }
    return {mae, rmse, mape, included_rows};
}

}  // namespace timber
