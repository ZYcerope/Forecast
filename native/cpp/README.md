# Forecast Update C++23 reference kernels

The C++23 library contains reference implementations for temporal fold boundaries and regression metric arithmetic. The exported target is `ForecastUpdate::kernel`, and the installed package supports `find_package(ForecastUpdateKernel CONFIG REQUIRED)`.

## Zero-copy metric interface

Metric inputs use `std::span<const double>`. A caller can pass a contiguous array, vector, or another supported contiguous range without allocating an intermediate input vector. The function validates both spans for matching length and finite values before accumulating metrics. Overflow produces an explicit exception.

## Build, test and install

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Debug -DFUP_ENABLE_SANITIZERS=ON
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure
    cmake --install build/native --prefix build/install

CI builds a separate downstream consumer against the installed package. AddressSanitizer and UndefinedBehaviorSanitizer are enabled in the native test lane.
