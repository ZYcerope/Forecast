#include "forecast_update/kernel.hpp"

#include <cmath>
#include <stdexcept>

namespace forecast_update {

std::vector<Fold> folds(
    std::size_t rows, std::size_t count, std::size_t width,
    std::size_t gap, std::size_t min_train
) {
    if (count < 2 || width == 0 || min_train == 0 || count > rows / width) {
        throw std::invalid_argument("invalid fold configuration");
    }
    const auto validation_rows = count * width;
    const auto first_start = rows - validation_rows;
    if (first_start < gap || first_start - gap < min_train) {
        throw std::invalid_argument("insufficient training observations");
    }

    std::vector<Fold> result;
    result.reserve(count);
    for (std::size_t index = 0; index < count; ++index) {
        const auto start = first_start + index * width;
        const auto end = start + width;
        if (end < start || start < gap) {
            throw std::overflow_error("fold boundary overflowed");
        }
        result.push_back({index + 1, start - gap, start, end});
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

    double absolute_sum = 0.0;
    double squared_sum = 0.0;
    double percentage_sum = 0.0;
    double target_sum = 0.0;
    double symmetric_sum = 0.0;
    std::size_t mape_rows = 0;
    std::size_t smape_rows = 0;

    for (std::size_t index = 0; index < actual.size(); ++index) {
        const double truth = actual[index];
        const double prediction = predicted[index];
        if (!std::isfinite(truth) || !std::isfinite(prediction)) {
            throw std::invalid_argument("non-finite metric input");
        }
        const double error = prediction - truth;
        if (!std::isfinite(error)) {
            throw std::overflow_error("metric difference overflowed");
        }

        const double absolute_error = std::abs(error);
        const double absolute_truth = std::abs(truth);
        const double denominator = absolute_truth + std::abs(prediction);
        if (!std::isfinite(denominator)) {
            throw std::overflow_error("percentage denominator overflowed");
        }

        absolute_sum += absolute_error;
        squared_sum += error * error;
        target_sum += absolute_truth;
        if (!std::isfinite(absolute_sum) || !std::isfinite(squared_sum)
            || !std::isfinite(target_sum)) {
            throw std::overflow_error("metric accumulation overflowed");
        }

        if (absolute_truth > epsilon) {
            percentage_sum += absolute_error / absolute_truth;
            ++mape_rows;
        }
        if (denominator > epsilon) {
            symmetric_sum += 2.0 * absolute_error / denominator;
            ++smape_rows;
        }
        if (!std::isfinite(percentage_sum) || !std::isfinite(symmetric_sum)) {
            throw std::overflow_error("percentage accumulation overflowed");
        }
    }

    const double count = static_cast<double>(actual.size());
    const double mae_value = absolute_sum / count;
    const double rmse_value = std::sqrt(squared_sum / count);
    const std::optional<double> mape_value = mape_rows > 0
        ? std::optional<double>(100.0 * percentage_sum / static_cast<double>(mape_rows))
        : std::nullopt;
    const std::optional<double> wape_value = target_sum > epsilon
        ? std::optional<double>(100.0 * absolute_sum / target_sum)
        : std::nullopt;
    const std::optional<double> smape_value = smape_rows > 0
        ? std::optional<double>(100.0 * symmetric_sum / static_cast<double>(smape_rows))
        : std::nullopt;

    if (!std::isfinite(mae_value) || !std::isfinite(rmse_value)
        || (mape_value && !std::isfinite(*mape_value))
        || (wape_value && !std::isfinite(*wape_value))
        || (smape_value && !std::isfinite(*smape_value))) {
        throw std::overflow_error("metric result overflowed");
    }
    return {mae_value, rmse_value, mape_value, mape_rows,
            wape_value, smape_value, smape_rows};
}

}  // namespace forecast_update
