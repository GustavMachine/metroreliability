# Acceptance gates

| Phase | Status | Evidence |
|---|---|---|
| F00 | Local structural review complete | CSV and PDF hashes, UCI row count and license, timestamps, signals, cadence and event coverage reviewed. Original archive unavailable. Publisher checksum and formal approval remain unverified. |
| F01 | Verified locally | 1,516,948 input and accepted rows, zero quarantined rows, SQLite integrity check, reconciled exports and no gap filling. |
| F02 | Candidate states verified against telemetry | February current/COMP bins checked against DV valve and TP2. All four event windows have state and pressure traces. Ambiguous samples and censored cycles remain visible. |
| F03 | Historical evaluation complete | Frozen statistical comparison, publisher-informed pressure rule and exploratory k-means. No model selected. |
| F04 | Historical evaluation complete | Four events, lead and coverage, observed exposure, three walk-forward policies and two hypothetical costs. Source timing ambiguity retained. |
| F05 | Browser acceptance complete | Three imports, keyboard replay, error recovery, condition and episode filters tested at 390 and 1280 px. [Public dashboard](https://gustavmachine.github.io/metroreliability/) verified under F07. |
| F06 | Verified locally | Power BI Desktop partition refresh and DAX reconciliation. Excel Desktop calculation and reconciliation. |
| F07 | Published and verified | 48 automated tests, reference environment, source attribution and versioned results. [GitHub CI](https://github.com/GustavMachine/metroreliability/actions/runs/47617094977) passed with acquisition skipped. The [Pages deployment](https://github.com/GustavMachine/metroreliability/actions/runs/47617104296) succeeded and all public assets matched the commit. |

## v1.0.0 release checks

| Check | Evidence |
|---|---|
| Automatic public reference replay | 545 source-verified observations with browser digest verification. |
| Investigation of missed lead windows | Original thresholds, excursion duration, score coverage and pressure limits examined for all four reports. |
| Chronological alternatives | Fixed protocol in Git before scoring, with February training, March calibration and April-onward test. Both detectors missed all four pre-start windows. |
| Project scope | Historical condition monitoring and anomaly detection. No validated advance-warning capability. |
| Native Power BI | PBIP reopened from disk, refreshed five tables and reconciled 13 totals plus a date slice. |
| Verification and release | 53 tests pass locally and in [GitHub CI](https://github.com/GustavMachine/metroreliability/actions/runs/47618209802). The [Pages deployment](https://github.com/GustavMachine/metroreliability/actions/runs/47618361357) and [live browser checks](https://gustavmachine.github.io/metroreliability/) passed. |

[Validation report](../reports/validation-v1.0.0.md) · [Frozen protocol](v1-protocol.md) · [Native Power BI verification](../reports/pbip-verification.json)
