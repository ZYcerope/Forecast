# Data contracts and ingestion

This package owns synthetic data, input validation, CSV ingestion, and point-in-time feature construction. Data is validated before it reaches model fitting. Keep validation rules close to the ingestion boundary and add regression tests for every new accepted or rejected input shape.
