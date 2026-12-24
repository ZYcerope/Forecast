#pragma once
#include <cstddef>
#include <optional>
#include <vector>
namespace timber {
struct Fold {std::size_t number,train_end,test_start,test_end;};
struct Metrics {double mae,rmse;std::optional<double> mape;std::size_t mape_rows;};
std::vector<Fold> folds(std::size_t,std::size_t,std::size_t,std::size_t,std::size_t);
Metrics metrics(const std::vector<double>&,const std::vector<double>&,double=1e-8);
}
