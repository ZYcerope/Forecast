# Forecast Update C++23 reference kernels

The C++23 library contains reference implementations for temporal fold boundaries and regression metric arithmetic. The exported target is `ForecastUpdate::kernel`, and the installed package supports `find_package(ForecastUpdateKernel CONFIG REQUIRED)`.

Build and test:

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Debug -DFUP_ENABLE_SANITIZERS=ON
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure
    cmake --install build/native --prefix build/install

CI builds a separate downstream consumer against the installed package. AddressSanitizer and UndefinedBehaviorSanitizer are enabled in the native test lane.
