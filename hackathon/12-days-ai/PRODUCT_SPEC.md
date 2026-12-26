# 12 Days of AI — Product Direction

## Working title

Batchwise

## Track

AI for Planet

## One-line product

A phone-first prep planner that helps small food vendors decide how much perishable food to prepare tomorrow using uncertainty-aware demand forecasting.

## User and problem

Primary user: an independent food stall, small caterer, or school canteen that records daily sales manually and decides preparation quantities from memory.

The user needs a practical answer to one question: “How many portions should I prepare tomorrow?”

Over-preparation can create avoidable food waste. Under-preparation can cause stockouts and lost sales. A useful tool must make this trade-off visible without pretending that a short or incomplete sales history produces certainty.

## Product experience

This is not a dashboard and not a generic chatbot.

The product is one focused mobile workflow:

1. Import a simple CSV or enter daily quantities.
2. Check date gaps, duplicate days, missing values, closures, and reported stockouts.
3. Generate a short preparation note for the next trading day.
4. Show a recommended preparation range, the main reasons, uncertainty, and the trade-off between leftovers and stockouts.
5. Export or copy a compact preparation note.

No charts, KPI panels, admin console, account system, or paid AI API are required for the first submission.

## AI and forecasting approach

The model must be honest about limited history.

- Start with transparent baselines such as last-value, weekday-seasonal, and rolling-median forecasts.
- Add a small-data model only when the input history passes explicit sufficiency checks.
- Compare candidate models with rolling-origin validation; never shuffle time-series rows.
- Select models using out-of-sample error, not training fit.
- Produce a prediction interval from held-out or out-of-fold errors and describe it as empirical, not guaranteed.
- Treat reported stockouts as censored demand rather than ordinary zero sales.
- Refuse to provide a confident recommendation when the data is insufficient or inconsistent.
- Keep explanations deterministic and tied to computed evidence. Do not let a language model invent causes.

The existing Forecast package is a useful engineering foundation for temporal validation, baseline comparisons, metrics, and evidence records. Its current default evaluation settings target long histories, so the hackathon app needs a separate short-history path rather than forcing small-vendor data through the long-series defaults.

## Evidence plan

The prototype must be evaluated against simple baselines and the user's usual estimate when that estimate can be recorded.

Primary measurements:

- Forecast error on chronological holdouts.
- Waste rate: unsold prepared portions divided by prepared portions.
- Stockout rate: trading periods when the item sold out before closing.
- Recommendation coverage and uncertainty calibration.
- Data-quality failures detected before forecasting.

A pilot must use anonymised daily counts only. Do not collect customer names, phone numbers, payment records, or other personal data.

Any impact claim must come from observed pilot measurements. Do not extrapolate global or national impact from a tiny test.

## Demo story

Show one vendor's real workflow, with consent:

1. A short statement of the preparation decision they currently make.
2. A small anonymised sales history.
3. The tool's data-quality check.
4. The next-day preparation range and its explanation.
5. A comparison against a simple baseline.
6. The limitations and what the pilot has not yet proven.

The first 30 seconds must identify the user and the problem. The remainder must demonstrate a real result rather than list features.

## Engineering constraints

- Build and test from a phone using GitHub's browser editor or Codespaces.
- Prefer a free, public-repository workflow and a deployable static/mobile-first experience.
- No paid model API, paid hosting, or required laptop.
- Keep the UI as a single focused workflow; do not add a dashboard.
- New source files must contain no comments or docstrings. Use descriptive names, types, tests, and external documentation instead.
- Keep the existing Forecast main branch unchanged. Work only on the dedicated hackathon branch until changes are reviewed.

## Submission alignment

The project is intended for AI for Planet because its direct outcome is helping food-service operators prevent avoidable over-preparation. The Devpost video must explicitly cover problem, solution, innovation, impact, and a working demonstration.

## Risks to resolve before final submission

- Obtain at least one real user interview or pilot with explicit consent.
- Confirm the app works with the actual length and quality of the user's sales records.
- Validate that the short-history model beats simple baselines; otherwise disclose that it does not.
- Confirm the official award terms and eligibility with the organiser because the main event page lists prizes while the separate rules page still says prizes are TBD.
- Keep all claims proportional to the evidence collected.
