# 21. Westminster Temporal Trust Foundation governance architecture

## Status and scope
This handbook describes a software reference model for programme governance. It does not certify a real entity, provide legal advice, perform fiduciary services, establish a trust, hold assets, or execute payments. A legal entity using a similar name must be independently verified through corporate and regulatory registers.

The implementation is a control-plane workflow. It records programme envelopes, applications, reviewer decisions, declarations, revisions, budget amendments, and oversight events. Monetary values are accounting commitments represented with fixed-precision decimal arithmetic. They are not balances held at a bank.

## Governance objects
A programme is the unit of delegated authority. Each programme has an identifier, reporting period, currency, budget ceiling, per-award cap, allowed categories, and activation status. An application belongs to one programme and includes an applicant, purpose, amount, risk band, submitter, due-diligence flag, lifecycle status, and revision counter.

An approval is scoped to one proposal revision and one stage. Stages include programme, finance, risk, and trustee review. Policy selects required stages from amount and risk. The submitter cannot review their own application, and one reviewer cannot satisfy multiple approval stages.

## Risk-based review
High risk requires risk review and completed due diligence before approval. Critical risk additionally requires trustee review. Classification is an internal workflow signal, not a legal or regulatory rating. Thresholds are illustrative and require independent approval before real use.

## Conflicts and abstention
A reviewer may record a relationship before recording a decision. Once recorded, the reviewer must abstain for that revision. Conflict records are append-only and scoped to the proposal revision. The software stores a declaration; it cannot determine whether the relationship disclosure is complete or truthful.

## Revisions and decisions
Reviewers can approve, reject, or request revisions. A revision-requested proposal cannot receive another decision until the original applicant resubmits it. Resubmission increments the revision number and preserves old decisions. Final approval requires all required stages to approve the same revision.

## Commitment control
The system checks total approved commitments inside a serialised SQLite write transaction before final approval. This reduces the risk of concurrent approvals independently passing against the same remaining balance. Amounts use Decimal, one programme currency, and two decimal places. No foreign-exchange conversion is performed.

Pending proposals are not approved commitments. Reports distinguish committed amounts from available programme headroom. A production finance system should also model pipeline exposure, cash flow, liabilities, and reconciliation evidence.

## Budget amendments
A budget amendment is a separate workflow. Finance and trustee approvals must be supplied by different reviewers. The proposer cannot approve their own amendment. A new limit cannot fall below existing commitments. The update and its audit event are committed in one transaction.

This workflow does not authorise a transfer, donation, payment, or contract variation. A real organisation requires independently approved finance procedures and evidence from its accounting system.

## Audit and oversight
Every state change appends an event containing canonical JSON, a UTC timestamp, aggregate ID, previous hash, and SHA-256 digest. Database triggers reject ordinary UPDATE and DELETE operations on the audit journal, decisions, conflicts, and amendment decisions. Verification recomputes the chain.

The hash chain is tamper-evident, not tamper-proof. A database owner could remove triggers or rewrite the file. Production deployments should anchor signed exports in independently administered storage, retain immutable backups, use protected signing keys, and conduct recovery tests.

## Operational roles
- Programme officer: eligibility and programme fit.
- Finance controller: budget capacity and financial evidence.
- Risk officer: risk and due-diligence review.
- Trustee: reserved decisions and oversight.

Role strings in a local demonstration are not identity credentials. A live service needs enterprise identity, scoped authorisation, MFA for privileged actions, authenticated decision context, and periodic access recertification.

## Minimum release checklist
1. Approve delegation and reviewer separation schedules.
2. Review currency, precision, and budget-amendment policies.
3. Define retention, privacy, disclosure, and record obligations.
4. Establish identity, authentication, authorisation, and independent logging.
5. Test failure recovery and concurrent approvals.
6. Export audit evidence to independently controlled storage.
7. Verify legal status and obtain jurisdiction-specific professional review.
8. Prohibit unsupported impact or compliance claims.
