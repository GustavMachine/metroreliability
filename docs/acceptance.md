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

See the [validation report](../reports/validation-v0.16.0.md) for results and limitations. Four reported episodes are insufficient for operational approval.
