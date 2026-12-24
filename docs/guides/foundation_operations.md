# Guide 31: Operating the Westminster governance workspace

## Install
Create and activate a virtual environment, upgrade pip, then install the project with its development profile. Use the full profile only when you need the analytical warehouse, dataframe, tuning, explainability, and interactive dashboard modules. The full profile is intentionally substantial.

## Initialise a database
    timber-foundation --database ./workspace.sqlite3 init

## Register a programme
    timber-foundation --database ./workspace.sqlite3 register-program --program-id community-2027 --name "Community Research" --period 2027 --budget-limit 250000 --max-single-award 50000 --currency USD --categories research,education,community

Identifiers are stable keys. Currency must be a three-letter uppercase code. Amounts must be positive and no more than two decimal places. The budget ceiling is a workflow commitment limit, not cash in a bank account.

## Submit and review proposals
Applications are created through FoundationEngine.submit_proposal. The caller supplies the programme, applicant, title, purpose, amount, currency, risk band, category, and due-diligence flag. The example at examples/westminster_demo.py demonstrates the service layer.

The review function accepts approve, reject, or request_revision. The actor role is mapped to a policy stage. High-risk approval requires due diligence. A conflicted reviewer must abstain. A single reviewer cannot satisfy multiple approval stages.

## Amend programme budgets
Open an amendment with propose_budget_amendment. Obtain a finance-controller decision and a separate trustee decision with review_budget_amendment. The new limit is applied only after both approvals. A reduction below approved commitments is rejected.

## Inspect reporting
    timber-foundation --database ./workspace.sqlite3 verify-audit
    timber-foundation --database ./workspace.sqlite3 report --program-id community-2027
    timber-foundation --database ./workspace.sqlite3 dashboard --program-id community-2027 --output artifacts/westminster.png

The FastAPI adapter is read-only. Run it behind an authenticated internal deployment wrapper, never as an open public endpoint.

## Archive and inspect events
With the full profile installed, use timber.warehouse.export_audit_parquet to create an archive and timber.warehouse.query_audit_parquet for analytical SQL. Use try/finally and call FoundationEngine.close() when the service is no longer needed.

## Production readiness
Before live deployment, add authentication, authorisation, MFA, request validation, secrets management, secure transport, privacy controls, monitoring, separate audit storage, recovery tests, legal review, and accounting-system reconciliation. This reference workflow is not a production trust-administration platform.
