cmake_minimum_required(VERSION 3.24)
project(ForecastUpdateKernelConsumer LANGUAGES CXX)

find_package(ForecastUpdateKernel CONFIG REQUIRED)

add_executable(forecast_update_consumer main.cpp)
target_link_libraries(forecast_update_consumer PRIVATE ForecastUpdate::kernel)

enable_testing()
add_test(NAME forecast_update_consumer COMMAND forecast_update_consumer)
