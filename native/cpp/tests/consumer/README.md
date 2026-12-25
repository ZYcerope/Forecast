# Installed CMake consumer test

This directory is a small downstream consumer used by CI. It finds the installed
ForecastUpdateKernel CMake package, links ForecastUpdate::kernel, and executes
both fold and metric calls. This verifies the exported package configuration,
headers, include directories and link target independently from the build tree.
