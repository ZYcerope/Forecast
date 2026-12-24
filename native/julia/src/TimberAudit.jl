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
    errors = abs.(y .- p)
    all(isfinite, errors) || throw(ArgumentError("metric difference overflowed"))
    result = sum(errors) / length(errors)
    isfinite(result) || throw(ArgumentError("MAE accumulation overflowed"))
    return result
end

function rmse(actual, predicted)
    y, p = aligned_vectors(actual, predicted)
    errors = y .- p
    all(isfinite, errors) || throw(ArgumentError("metric difference overflowed"))
    result = sqrt(sum(abs2, errors) / length(errors))
    isfinite(result) || throw(ArgumentError("RMSE accumulation overflowed"))
    return result
end

"""
    mape(actual, predicted; epsilon=1e-8)

Return percentage MAPE and the number of non-zero target rows. Rows with
absolute target values at or below epsilon are excluded, matching timber's
Python metric contract. The percentage is returned in percentage points.
"""
function mape(actual, predicted; epsilon::Real=1e-8)
    y, p = aligned_vectors(actual, predicted)
    (epsilon isa Bool || !isfinite(epsilon) || epsilon < 0) &&
        throw(ArgumentError("epsilon must be finite and non-negative"))
    errors = y .- p
    all(isfinite, errors) || throw(ArgumentError("metric difference overflowed"))
    included = abs.(y) .> epsilon
    count = sum(included)
    count == 0 && return (value=missing, rows=0, total_rows=length(y))
    percentage_errors = abs.(errors[included] ./ y[included])
    all(isfinite, percentage_errors) || throw(ArgumentError("MAPE calculation overflowed"))
    percentage = sum(percentage_errors) / count * 100
    isfinite(percentage) || throw(ArgumentError("MAPE accumulation overflowed"))
    return (value=percentage, rows=count, total_rows=length(y))
end

function _as_int(value, field; minimum=0)
    (value isa Bool || !(value isa Integer)) &&
        throw(ArgumentError("$(field) must be an integer"))
    converted = try
        Int(value)
    catch
        throw(ArgumentError("$(field) is outside the supported integer range"))
    end
    converted >= minimum || throw(ArgumentError("$(field) must be at least $(minimum)"))
    return converted
end

"""
    expanding_window_folds(rows; n_splits=8, test_size=90, gap=14, min_train_size=540)

Create non-overlapping chronological folds. Returned ranges are one-based and
inclusive, while reported boundary fields match Python's zero-based,
end-exclusive fold convention.
"""
function expanding_window_folds(rows::Integer; n_splits::Integer=8,
                                test_size::Integer=90, gap::Integer=14,
                                min_train_size::Integer=540)
    row_count = _as_int(rows, "rows"; minimum=1)
    split_count = _as_int(n_splits, "n_splits"; minimum=2)
    width = _as_int(test_size, "test_size"; minimum=1)
    embargo = _as_int(gap, "gap"; minimum=0)
    minimum_history = _as_int(min_train_size, "min_train_size"; minimum=1)
    validation_rows = try
        Base.Checked.checked_mul(split_count, width)
    catch
        throw(ArgumentError("requested validation size overflows"))
    end
    first_start = try
        Base.Checked.checked_sub(row_count, validation_rows)
    catch
        throw(ArgumentError("insufficient observations for requested folds"))
    end
    first_train_end = try
        Base.Checked.checked_sub(first_start, embargo)
    catch
        throw(ArgumentError("insufficient observations for requested embargo"))
    end
    first_train_end >= minimum_history ||
        throw(ArgumentError("insufficient observations for requested folds"))

    folds = NamedTuple[]
    for index in 0:(split_count - 1)
        offset = try
            Base.Checked.checked_mul(index, width)
        catch
            throw(ArgumentError("fold offset overflows"))
        end
        start = Base.Checked.checked_add(first_start, offset)
        train_end = Base.Checked.checked_sub(start, embargo)
        test_end = Base.Checked.checked_add(start, width)
        push!(folds, (
            number=index + 1,
            train_end=train_end,
            test_start=start,
            test_end=test_end,
            train=1:train_end,
            embargo=(train_end + 1):start,
            test=(start + 1):test_end,
        ))
    end
    return folds
end

end # module TimberAudit
