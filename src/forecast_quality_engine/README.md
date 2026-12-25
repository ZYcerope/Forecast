# Forecast Quality Engine compatibility namespace

This namespace is retained for applications that adopted the earlier
forecast_quality_engine import path.

New applications should use forecast_update:

    from forecast_update import __version__
    from forecast_update.validation import expanding_window_folds

The historical timber import namespace also remains available during the
0.2.x migration period. Use one namespace consistently within a Python
process, because loading the same implementation module under two distinct
import names can create different class identities.
