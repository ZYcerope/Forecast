# C++23 reference kernels

The C++23 library contains reference implementations for fold boundaries and regression metric arithmetic. The canonical CMake target is forecast_quality_engine_kernel. The historical timber_kernel target remains as an alias during the 0.2.x migration series.

The metric structure exposes MAE, RMSE, optional MAPE, optional WAPE, and optional sMAPE together with eligible-row counts. Optional values preserve undefined denominator cases instead of encoding them as zero.

Build and test from the repository root:

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Debug -DFQE_ENABLE_SANITIZERS=ON
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure

The CI job enables AddressSanitizer and UndefinedBehaviorSanitizer. C++26 is not forced into the baseline while compiler and standard-library support remains partial.
