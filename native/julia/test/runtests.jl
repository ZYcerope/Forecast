using Test
using TimberAudit

@testset "Metric parity" begin
    actual = [10.0, 20.0, 0.0]
    predicted = [12.0, 18.0, 5.0]
    @test mae(actual, predicted) ≈ 3.0
    @test rmse(actual, predicted) ≈ sqrt(11.0)
    result = mape(actual, predicted)
    @test result.value ≈ 15.0
    @test result.rows == 2
    @test result.total_rows == 3
end

@testset "MAPE denominator policy and invalid inputs" begin
    @test ismissing(mape([0.0, 0.0], [1.0, 2.0]).value)
    @test_throws ArgumentError mape([1.0], [1.0]; epsilon=NaN)
    @test_throws ArgumentError mape([1.0], [1.0]; epsilon=true)
    @test_throws ArgumentError mae(Float64[], Float64[])
    @test_throws ArgumentError rmse([1.0], [1.0, 2.0])
    @test_throws ArgumentError mae([1e308], [-1e308])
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
    @test_throws ArgumentError expanding_window_folds(100; n_splits=true)
    @test_throws ArgumentError expanding_window_folds(100; test_size=10, gap=true)
end
