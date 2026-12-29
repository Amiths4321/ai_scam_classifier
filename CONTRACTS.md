# Phishing & Financial Scam Message Classifier — Contracts (v0.1)

Status: DRAFT for review. No model code exists yet.

## 1. Problem
Flag inbound messages (SMS/email-style text) that are likely phishing or financial scam attempts, so a fraud team can prioritise review. This is a triage aid, not an automatic block.

## 2. Data
- Source: SYNTHETIC only. Messages are generated from templates with placeholder slots (fake names, fake account-style tokens, fake URLs on reserved domains such as example.com). No real customer, employee, or suspicious-activity data.
- Labels: `label` in {0 = benign, 1 = scam/phishing}, plus `scam_type` (optional, for analysis only).
- Any real or de-identified dataset requires explicit written approval and is out of scope for v0.1.

## 3. Input contract
| Field        | Type   | Required | Rule |
|--------------|--------|----------|------|
| message_id   | str    | yes      | non-empty, unique per batch, `^[A-Za-z0-9_-]{1,64}$` |
| text         | str    | yes      | non-null after whitespace strip; length 1..5000 chars |
| received_at  | str    | yes      | ISO-8601 datetime |
| label        | int    | train/eval only | in {0,1} |

Schema drift: extra fields are ignored and counted under a drift code (no crash).

## 4. Output contract
Per message:
- `message_id`
- `score` (float in [0,1]) — calibrated probability of scam
- `decision` in {`ALERT`, `REVIEW`, `PASS`} from thresholds (thresholds set on a validation split, not the test split)
- `rule_codes` — list of deterministic codes that fired (e.g. `URL_SHORTENER`, `URGENCY_PHRASE`, `CREDENTIAL_REQUEST`)

## 5. Deterministic vs model responsibilities
- Deterministic (no ML): schema validation, ID/datetime format, length limits, whitespace/null normalisation, rule codes.
- Model (scikit-learn baseline first; PyTorch only later if justified): score only.
- Rule codes are explanations and never silently override the model score.

## 6. Failure modes and fallbacks
| Condition | Behaviour |
|-----------|-----------|
| Missing input file | stop, error code `E_NO_INPUT` |
| Required field missing or null | record HOLD with `E_MISSING_<FIELD>`; not scored |
| Whitespace-only text | normalise to null, then HOLD |
| Duplicate message_id | keep first, flag `E_DUP_ID` |
| Unknown schema version | stop batch, `E_SCHEMA_VERSION` |
| Model artifact missing or version mismatch | stop, `E_MODEL_ARTIFACT` (never guess a default model) |

Holds (missing data) are kept separate from warnings (format/consistency) and from routing decisions (ALERT/REVIEW/PASS).

## 7. Privacy and auditability
- Logs and exports contain only: message_id, rule codes, error codes, timestamps, model and rule versions, and counts.
- Message text is never logged, printed, or exported by default. A debug flag is out of scope for v0.1.

## 8. Evaluation (defined before modelling)
- Primary: PR-AUC; precision and recall at the chosen threshold.
- Business: false-positive rate; alert yield (scams caught per 100 alerts); investigator workload (alerts/day on the synthetic stream); time-to-detect in stream order.
- Baseline: majority class; keyword/rule-only scorer. The model must beat the rule baseline on PR-AUC to justify its complexity.
- Robustness: performance on held-out scam_type families not seen in training, and under light text perturbation (case, punctuation, whitespace).
- Split: train / validation (threshold selection) / test (reported once).

## 9. Non-goals (v0.1) and milestones
- No real-time streaming, no network calls, no real customer data, no live blocking, no graph/transaction-network analysis (later extension).
- UI (Streamlit) is milestone M5, built only after core logic and pytest regression tests pass (M1–M4). The UI is a thin view over the same output contract and never holds scoring logic.
  - M1: schema + deterministic rules + tests
  - M2: synthetic generator + baseline evaluation
  - M3: scikit-learn model + threshold selection on validation data
  - M4: final test-set report, privacy/audit checks
  - M5: Streamlit demo (batch upload → decisions table, synthetic data only by default)

## 10. Assumptions to confirm
- A. Synthetic generator is acceptable as the sole data source for v0.1.
- B. Decision thresholds are the fraud team's policy, set on validation data.
- C. Python 3.11+, pandas, scikit-learn, pytest. PyTorch and graph tools deferred.
