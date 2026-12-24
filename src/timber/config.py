"""Validated experiment defaults."""
DEFAULTS={"seed":20261224,"n_splits":8,"test_size":90,"gap":14,
          "min_train_size":540,"holdout_size":180,"selection_metric":"mae"}
def validate_config(config: dict) -> dict:
    merged={**DEFAULTS,**config}
    if merged["n_splits"]<2 or merged["test_size"]<=0 or merged["gap"]<0:
        raise ValueError("invalid temporal validation parameters")
    return merged
