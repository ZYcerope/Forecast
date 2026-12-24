using Test
using TimberAudit

@testset "Metric parity" begin
    actual = [1.0, 2.0, 4.0]
    predicted = [1.5, 1.5, 4.5]
    @test mae(actual, predicted) ≈ 1 / 3
    @test rmse(actual, predicted) ≈ 0.5
end

@testset "MAPE zero-row policy" begin
    result = mape([2.0, 0.0, 4.0], [3.0, 1.0, 3.0])
    @test result.value ≈ 37.5
    @test result.rows == 2
    @test result.total_rows == 3
    @test ismissing(mape([0.0, 0.0], [1.0, 2.0]).value)
end

@testset "Expanding-window boundaries" begin
    folds = expanding_window_folds(100; n_splits=3, test_size=10, gap=5, min_train_size=40)
    @test length(folds) == 3
    @test folds[1].train_end == 65
    @test folds[1].test_start == 70
    @test folds[1].test_end == 80
    @test length(folds[1].embargo) == 5
    @test length(folds[1].test) == 10
    @test folds[3].test == 91:100
    @test_throws ArgumentError expanding_window_folds(20; n_splits=8, test_size=10)
end

@testset "Input boundaries" begin
    @test_throws ArgumentError mae(Float64[], Float64[])
    @test_throws ArgumentError rmse([1.0], [1.0, 2.0])
    @test_throws ArgumentError mape([1.0], [Inf])
end
