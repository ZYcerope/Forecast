module TimberAudit

export mae, rmse, mape, expanding_window_folds

function aligned_vectors(actual, predicted)
    y = Float64.(collect(actual))
    p = Float64.(collect(predicted))
    isempty(y) && throw(ArgumentError("metric vectors must be non-empty"))
    length(y) == length(p) || throw(ArgumentError("metric vectors must have equal length"))
    all(isfinite, y) || throw(ArgumentError("actual values must be finite"))
    all(isfinite, p) || throw(ArgumentError("predicted values must be finite"))
    return y, p
end

function mae(actual, predicted)
    y, p = aligned_vectors(actual, predicted)
    return sum(abs.(y .- p)) / length(y)
end

function rmse(actual, predicted)
    y, p = aligned_vectors(actual, predicted)
    errors = y .- p
    return sqrt(sum(abs2, errors) / length(errors))
end

"""
    mape(actual, predicted; epsilon=1e-8)

Return percentage MAPE and the number of non-zero target rows. Rows with
absolute target values at or below epsilon are excluded, matching timber's
Python metric contract. The percentage is returned in percentage points.
"""
function mape(actual, predicted; epsilon::Real=1e-8)
    y, p = aligned_vectors(actual, predicted)
    isfinite(epsilon) && epsilon >= 0 || throw(ArgumentError("epsilon must be finite and non-negative"))
    included = abs.(y) .> epsilon
    count = sum(included)
    count == 0 && return (value=missing, rows=0, total_rows=length(y))
    percentage = sum(abs.((y[included] .- p[included]) ./ y[included])) / count * 100
    return (value=percentage, rows=count, total_rows=length(y))
end

"""
    expanding_window_folds(rows; n_splits=8, test_size=90, gap=14, min_train_size=540)

Create non-overlapping chronological folds. Returned ranges are one-based and
inclusive, while the reported boundary fields match Python's zero-based,
end-exclusive fold convention.
"""
function expanding_window_folds(rows::Integer; n_splits::Integer=8,
                                test_size::Integer=90, gap::Integer=14,
                                min_train_size::Integer=540)
    n_splits >= 2 || throw(ArgumentError("n_splits must be at least two"))
    test_size >= 1 || throw(ArgumentError("test_size must be positive"))
    gap >= 0 || throw(ArgumentError("gap must be non-negative"))
    min_train_size >= 1 || throw(ArgumentError("min_train_size must be positive"))
    first_start = rows - n_splits * test_size
    first_start - gap >= min_train_size ||
        throw(ArgumentError("insufficient observations for requested folds"))
    folds = NamedTuple[]
    for i in 0:(n_splits - 1)
        start = first_start + i * test_size
        train_end = start - gap
        push!(folds, (
            number=i + 1,
            train_end=train_end,
            test_start=start,
            test_end=start + test_size,
            train=1:train_end,
            embargo=(train_end + 1):start,
            test=(start + 1):(start + test_size),
        ))
    end
    return folds
end

end # module TimberAudit
