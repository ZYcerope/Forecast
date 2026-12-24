#include "timber/kernel.hpp"

#include <cmath>
#include <stdexcept>

namespace timber {

std::vector<Fold> folds(
    std::size_t rows,
    std::size_t count,
    std::size_t width,
    std::size_t gap,
    std::size_t min_train
) {
    if (count < 2 || width == 0 || min_train == 0 || count > rows / width) {
        throw std::invalid_argument("invalid fold configuration");
    }
    const auto first = rows - count * width;
    if (first < gap || first - gap < min_train) {
        throw std::invalid_argument("insufficient training observations");
    }

    std::vector<Fold> result;
    result.reserve(count);
    for (std::size_t index = 0; index < count; ++index) {
        const auto start = first + index * width;
        result.push_back({index + 1, start - gap, start, start + width});
    }
    return result;
}

Metrics metrics(
    const std::vector<double>& actual,
    const std::vector<double>& predicted,
    double epsilon
) {
    if (
        actual.empty()
        || actual.size() != predicted.size()
        || !std::isfinite(epsilon)
        || epsilon < 0.0
    ) {
        throw std::invalid_argument("invalid metric input");
    }

    double absolute_error_sum = 0.0;
    double squared_error_sum = 0.0;
    double percentage_error_sum = 0.0;
    double absolute_actual_sum = 0.0;
    double symmetric_percentage_sum = 0.0;
    std::size_t mape_rows = 0;
    std::size_t smape_rows = 0;

    for (std::size_t index = 0; index < actual.size(); ++index) {
        const double truth = actual[index];
        const double prediction = predicted[index];
        if (!std::isfinite(truth) || !std::isfinite(prediction)) {
            throw std::invalid_argument("non-finite metric input");
        }

        const double error = prediction - truth;
        const double absolute_error = std::abs(error);
        const double absolute_truth = std::abs(truth);
        const double absolute_prediction = std::abs(prediction);
        absolute_error_sum += absolute_error;
        squared_error_sum += error * error;
        absolute_actual_sum += absolute_truth;

        if (absolute_truth > epsilon) {
            percentage_error_sum += absolute_error / absolute_truth;
            ++mape_rows;
        }

        const double symmetric_denominator = absolute_truth + absolute_prediction;
        if (symmetric_denominator > epsilon) {
            symmetric_percentage_sum += 2.0 * absolute_error / symmetric_denominator;
            ++smape_rows;
        }
    }

    const double count = static_cast<double>(actual.size());
    const std::optional<double> mape = mape_rows > 0
        ? std::optional<double>(100.0 * percentage_error_sum / static_cast<double>(mape_rows))
        : std::nullopt;
    const std::optional<double> wape = absolute_actual_sum > epsilon
        ? std::optional<double>(100.0 * absolute_error_sum / absolute_actual_sum)
        : std::nullopt;
    const std::optional<double> smape = smape_rows > 0
        ? std::optional<double>(200.0 * symmetric_percentage_sum / static_cast<double>(smape_rows))
        : std::nullopt;

    return {
        absolute_error_sum / count,
        std::sqrt(squared_error_sum / count),
        mape,
        mape_rows,
        wape,
        smape,
        smape_rows
    };
}

}
