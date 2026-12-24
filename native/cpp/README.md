# C++20 reference kernels

The C++20 library contains reference implementations for fold boundaries and regression metric arithmetic. CMake builds the library and registers the conformance executable with CTest.

The metric structure exposes MAE, RMSE, optional MAPE, optional WAPE, and optional sMAPE together with eligible-row counts. Optional values preserve undefined denominator cases instead of encoding them as zero.

Build and test from the repository root:

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Release
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure
