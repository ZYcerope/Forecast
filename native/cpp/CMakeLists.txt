cmake_minimum_required(VERSION 3.24)
project(ForecastQualityEngineKernel LANGUAGES CXX)

option(
    FQE_ENABLE_SANITIZERS
    "Enable AddressSanitizer and UndefinedBehaviorSanitizer"
    OFF
)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(forecast_quality_engine_kernel src/kernel.cpp)
target_include_directories(forecast_quality_engine_kernel PUBLIC include)

# Keep the historical target as a build-system compatibility alias.
add_library(timber_kernel ALIAS forecast_quality_engine_kernel)

add_executable(forecast_quality_engine_kernel_test tests/test.cpp)
target_link_libraries(
    forecast_quality_engine_kernel_test
    PRIVATE forecast_quality_engine_kernel
)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    foreach(target forecast_quality_engine_kernel forecast_quality_engine_kernel_test)
        target_compile_options(
            ${target}
            PRIVATE
            -Wall
            -Wextra
            -Wpedantic
            -Wconversion
            -Wsign-conversion
            -Wshadow
            -Wformat=2
            -fstack-protector-strong
        )

        if(UNIX AND NOT APPLE)
            target_link_options(${target} PRIVATE -Wl,-z,relro,-z,now)
        endif()

        if(FQE_ENABLE_SANITIZERS)
            target_compile_options(
                ${target}
                PRIVATE
                -fsanitize=address,undefined
                -fno-omit-frame-pointer
            )
            target_link_options(${target} PRIVATE -fsanitize=address,undefined)
        endif()
    endforeach()
elseif(FQE_ENABLE_SANITIZERS)
    message(FATAL_ERROR "FQE_ENABLE_SANITIZERS requires GCC or Clang")
endif()

enable_testing()
add_test(
    NAME forecast_quality_engine_kernel_test
    COMMAND forecast_quality_engine_kernel_test
)
