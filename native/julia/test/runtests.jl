using Test
using ForecastUpdateAudit

@testset "Metric parity" begin
    actual = [10.0, 20.0, 0.0]
    predicted = [12.0, 18.0, 5.0]
    @test mae(actual, predicted) ≈ 3.0
    @test rmse(actual, predicted) ≈ sqrt(11.0)
    @test mape(actual, predicted).value ≈ 15.0
    @test mape(actual, predicted).rows == 2
    @test wape(actual, predicted).value ≈ 30.0
    expected_smape = (200 * 2 / 22 + 200 * 2 / 38 + 200 * 5 / 5) / 3
    @test smape(actual, predicted).value ≈ expected_smape
    @test smape(actual, predicted).rows == 3
end

@testset "Zero denominator policy" begin
    actual = [0.0, 0.0]
    predicted = [0.0, 0.0]
    @test ismissing(mape(actual, predicted).value)
    @test ismissing(wape(actual, predicted).value)
    @test ismissing(smape(actual, predicted).value)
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
    @test_throws ArgumentError wape([1.0], [1.0]; epsilon=NaN)
end

@testset "Canonical and compatibility module names" begin
    @test ForecastUpdateAudit.TimberAudit.mae([1.0], [2.0]) == 1.0
end
