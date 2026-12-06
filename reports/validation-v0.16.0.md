# MetroReliability v0.16.0 validation

The study processed the supplied MetroPT-3 export in place. All **1,516,948 observations** reconciled through SQLite and BI, with zero quarantines. None of the evaluated methods alerted before the start time recorded for any of the four episodes.

## Source and data integrity

- CSV SHA-256 `db30ccb4ea402e3c8bf2c99db06e288d4f2a772f6928f9dbe26a920d69793e24`.
- PDF SHA-256 `b00fac0e8899854078309bef4ad480d82ecf14dc81c5097c3646973e824127`.
- The CSV matches UCI's published row count and 15 sensor fields. The PDF describes 15,169,480 readings logged at 1 Hz. The CSV's index advances by ten per row and the modal time interval is ten seconds. This supports the interpretation that the CSV represents a lower-cadence export. Original archive bytes and a publisher checksum were unavailable. [UCI dataset and license](https://archive.ics.uci.edu/dataset/791/metropt%2B3%2Bdataset)
- The CSV spans 2020-02-01 00:00:00 through 2020-09-01 03:59:50 on an unverified source clock. The audit found no invalid values, duplicate timestamps or out-of-order steps. It measured 351 intervals over 20 seconds. The study accepts consecutive gaps up to 13 seconds and divides the series into 368 segments. Features and alerts reset at discontinuities.
- The PDF repeats the first report ID and gives an April maintenance note for a May event. The event register preserves that conflict. E01 has day-level onset precision. The audit uses inclusive reported endpoints, while the evaluation windows are half-open.

[Machine-readable audit](audit.json) Â· [Event register](../config/events.csv)

## Operational states

The February reference used 1 A and 5.5 A as current thresholds, with COMP=0 required for the loaded state. Among February samples at 5.5â€“8.5 A (lower bound exclusive), 12,071 showed COMP=0 and DV valve active, with median TP2 of 9.478 bar. Another 46 in that current band had the opposite valve signals. The 956 February samples in the 1â€“5.5 A band with COMP=0 are another counterexample to a clean current-only state split. Contradictory conditions remain unclassified where the rule requires agreement. The study counted 56 complete cycles after conservative censoring.

## Holdout and comparison

February was the reference, March was calibration, and April onward was held out. The statistical methods used a 0.995 state-specific quantile, six-hour lead window, 30-second persistence and 13-second gap limit. The physical rule used reservoir pressure below 7 bar as a proxy for the documented low-pressure threshold. The exploratory ML comparison used eight k-means prototypes per state, 12 iterations and a deterministic training subsample of up to 4,096 points per state. It was added after the primary evaluation and used the same reference, calibration and test boundaries. No thresholds were tuned using holdout labels.

| Method | E01 | E02 | E03 | E04 | Unmatched per 24 observed hours |
|---|---|---|---|---|---:|
| Robust maximum | Partial coverage | Partial coverage | Partial coverage | Partial coverage | 0.0695 |
| Covariance distance | Partial coverage | Partial coverage | Partial coverage | Partial coverage | 0.0695 |
| Physical pressure rule | Partial coverage | Missed | 33 h 43 min after start | 2 h 55 min after start | 0.7015 |
| Exploratory k-means | Partial coverage | Partial coverage | Partial coverage | 8 min 56 s after start | 0.4865 |

Both statistical methods had eight unmatched activations in 2,762.58 scored hours outside episode and lead windows. Their coverage in those combined windows was 76.1%, 79.9%, 43.0% and 73.5% for E01 through E04. The physical rule had 84 unmatched activations in 2,873.78 observed hours outside windows. K-means had 56 in 2,762.58 scored hours. Unreported faults make the unmatched rate an alert-burden estimate. For the physical rule, reservoir pressure fell to 2.806 bar within E03 and 5.924 bar within E04. A low-pressure alert after a reported start has limited value as advance warning.

The walk-forward output contains all 24 combinations across four episodes, two statistical methods and three frozen policies. Each returned insufficient coverage with zero episode matches. Its two cost scenarios use hypothetical inspection-to-miss costs of 1:10 and 1:100. The experiment leaves costs undefined where coverage is insufficient.

## Verification

- Reference environment used Python 3.12.16, pandas 3.0.1 and NumPy 2.3.5. [48 passing tests](tests.txt)
- Two complete ETL rebuilds into the same directory reproduced the manifest. SQLite `quick_check` returned `ok`. Both supplementary study reports reproduced their SHA-256 hashes. The BI hourly facts reconciled to 4,206.2767 observed hours.
- Chromium checks covered keyboard interaction, mobile and desktop layout, invalid input, all three real JSON imports, playback and filtering. [Browser checks](browser-checks.txt)
- Excel recalculated eight indicators. Power BI Desktop refreshed five partitions and reconciled 13 totals plus three date-filtered measures. [Excel evidence](excel-reconciliation.json) Â· [Power BI evidence](power-bi-reconciliation.json)
- Repository-wide Ruff and Pyright checks report inherited findings. The two added study modules pass Ruff and Pyright. The [GitHub CI run](https://github.com/GustavMachine/metroreliability/actions/runs/47617094977) passed and skipped acquisition. The [Pages deployment](https://github.com/GustavMachine/metroreliability/actions/runs/47617104296) succeeded. The public console returned HTTP 200 and all four assets matched the deployed commit. [Public console](https://gustavmachine.github.io/metroreliability/)

[Reproduction](../docs/reproduce.md) Â· [Acceptance gates](../docs/acceptance.md)
