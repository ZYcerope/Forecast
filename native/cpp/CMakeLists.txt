cmake_minimum_required(VERSION 3.24)
project(ForecastUpdateKernel VERSION 0.2.2.2 LANGUAGES CXX)

option(
    FUP_ENABLE_SANITIZERS
    "Enable AddressSanitizer and UndefinedBehaviorSanitizer"
    OFF
)
option(
    FQE_ENABLE_SANITIZERS
    "Deprecated compatibility alias for FUP_ENABLE_SANITIZERS"
    OFF
)

if(FQE_ENABLE_SANITIZERS)
    message(DEPRECATION "FQE_ENABLE_SANITIZERS is deprecated; use FUP_ENABLE_SANITIZERS.")
    set(FUP_ENABLE_SANITIZERS ON)
endif()

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

add_library(forecast_update_kernel src/kernel.cpp)
add_library(ForecastUpdate::kernel ALIAS forecast_update_kernel)
add_library(forecast_quality_engine_kernel ALIAS forecast_update_kernel)
add_library(timber_kernel ALIAS forecast_update_kernel)

target_include_directories(
    forecast_update_kernel
    PUBLIC
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>
)

set_target_properties(
    forecast_update_kernel
    PROPERTIES
        VERSION ${PROJECT_VERSION}
        SOVERSION 0
        EXPORT_NAME kernel
)

add_executable(forecast_update_kernel_test tests/test.cpp)
target_link_libraries(forecast_update_kernel_test PRIVATE forecast_update_kernel)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    foreach(target forecast_update_kernel forecast_update_kernel_test)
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
    endforeach()

    if(UNIX AND NOT APPLE)
        target_link_options(
            forecast_update_kernel_test
            PRIVATE
                -Wl,-z,relro,-z,now
        )
    endif()

    if(FUP_ENABLE_SANITIZERS)
        foreach(target forecast_update_kernel forecast_update_kernel_test)
            target_compile_options(
                ${target}
                PRIVATE
                    -fsanitize=address,undefined
                    -fno-omit-frame-pointer
            )
        endforeach()
        target_link_options(
            forecast_update_kernel
            INTERFACE
                -fsanitize=address,undefined
        )
        target_link_options(
            forecast_update_kernel_test
            PRIVATE
                -fsanitize=address,undefined
        )
    endif()
elseif(FUP_ENABLE_SANITIZERS)
    message(FATAL_ERROR "FUP_ENABLE_SANITIZERS requires GCC or Clang")
endif()

enable_testing()
add_test(
    NAME forecast_update_kernel_test
    COMMAND forecast_update_kernel_test
)

configure_package_config_file(
    cmake/ForecastUpdateKernelConfig.cmake.in
    ${CMAKE_CURRENT_BINARY_DIR}/ForecastUpdateKernelConfig.cmake
    INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/ForecastUpdateKernel
)
write_basic_package_version_file(
    ${CMAKE_CURRENT_BINARY_DIR}/ForecastUpdateKernelConfigVersion.cmake
    VERSION ${PROJECT_VERSION}
    COMPATIBILITY SameMajorVersion
)

install(
    TARGETS forecast_update_kernel
    EXPORT ForecastUpdateKernelTargets
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(
    EXPORT ForecastUpdateKernelTargets
    FILE ForecastUpdateKernelTargets.cmake
    NAMESPACE ForecastUpdate::
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/ForecastUpdateKernel
)
install(
    FILES
        ${CMAKE_CURRENT_BINARY_DIR}/ForecastUpdateKernelConfig.cmake
        ${CMAKE_CURRENT_BINARY_DIR}/ForecastUpdateKernelConfigVersion.cmake
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/ForecastUpdateKernel
)
