# Forecast Update C++23 reference kernels

The C++23 library contains reference implementations for temporal fold boundaries and regression metric arithmetic. The exported CMake target is ForecastUpdate::kernel. The historical timber_kernel and forecast_quality_engine_kernel target aliases remain during the 0.2.x migration series.

## Numeric contract

The metric structure exposes MAE, RMSE, optional MAPE, optional WAPE and optional sMAPE together with eligible-row counts. Optional values preserve undefined denominator cases instead of encoding them as zero. Non-finite inputs and arithmetic overflow are rejected.

## Build, test and install

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Debug -DFUP_ENABLE_SANITIZERS=ON
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure
    cmake --install build/native --prefix build/install

An installed consumer can use find_package(ForecastUpdateKernel CONFIG REQUIRED) and link ForecastUpdate::kernel. AddressSanitizer and UndefinedBehaviorSanitizer are enabled in CI.
