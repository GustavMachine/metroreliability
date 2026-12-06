# MetroReliability v1.0.0 validation

MetroReliability is an industrial condition-monitoring and anomaly-detection platform demonstrated on historical railway compressor telemetry. It provides replay, operational state estimates, anomaly scoring, coverage accounting, and maintenance review. The evaluated methods produced **zero pre-start alerts across four reported episodes**. This study did not establish predictive performance.

## Public replay

The automatic reference replay combines 545 real observations and six channels from 1 February 2020, 01:00–02:30 on the source clock. It includes a complete operating cycle and weighs 91,466 bytes before transport compression. The browser verifies an embedded SHA-256 integrity digest before loading it. Every timestamp and sensor value was checked against the source CSV, with at most 5.1 × 10⁻¹¹ absolute error from serialization. [UCI MetroPT-3 and CC BY 4.0 license](https://archive.ics.uci.edu/dataset/791/metropt%2B3%2Bdataset)

## Why the original methods did not anticipate the reports

The statistical detectors required 30 uninterrupted seconds at or above their state-specific thresholds. The following six-hour diagnostics use the original frozen scores. A crossing on one observation has an observed span of zero seconds.

| Event | Minimum reservoir pressure, bar | Scored / received samples | Distance crossings | Robust-max crossings | Longest crossing, either |
|---|---:|---:|---:|---:|---:|
| E01 | 8.248 | 1,790 / 1,790 | 0 | 0 | 0 s |
| E02 | 8.026 | 2,137 / 2,179 | 6 | 7 | 0 s |
| E03 | 7.858 | 2,129 / 2,179 | 26 | 26 | 10 s |
| E04 | 7.890 | 2,087 / 2,179 | 5 | 11 | 10 s |

E01 stayed below both statistical thresholds; E02–E04 had excursions too short to persist. Ambiguous states reduced scoring opportunities. Reservoir pressure stayed above the original physical rule's 7 bar threshold in all four six-hour lead windows. The pressure rule alerted during E03 and E04, and k-means alerted during E04. E01 uses a day-precision start and E02 has a conflicting maintenance note. Downstream demand is unmeasured, so load changes, restrictions, and leakage can have overlapping signatures. The evidence identifies why the alert logic did not fire, while the physical causes of the misses remain unknown. [Previous study](validation-v0.16.0.md) · [Event register](../config/events.csv)

## Chronological alternatives

The protocol was committed before computing alternative scores. February supplied feature reference statistics, March supplied thresholds, and April onward supplied retrospective outcomes. Loaded duty, pressure deficit and panel-to-reservoir pressure difference were computed in completed five-minute bins. The directional maximum tests pointwise deviations. EWMA tests deviations sustained across successive bins. All smoothing resets at invalid bins, gaps and split boundaries. No choices were adjusted using alternative test outcomes. The four episodes had already been inspected in earlier work, so independent confirmation requires a new series. [Frozen protocol](../docs/v1-protocol.md) · [NIST EWMA reference](https://www.itl.nist.gov/div898/handbook/mpc/section3/pmc324.htm)

| Detector | Episodes alerted before start at 1 / 6 / 24 h | First E03 alert after start | First E04 alert after start | Unmatched per observed day |
|---|---:|---:|---:|---:|
| Directional maximum | 0 / 0 / 0 of 4 | 1 h 05 min | 2 h 30 min | 0.2215 |
| Directional EWMA | 0 / 0 / 0 of 4 | 34 h 10 min | 3 h 20 min | 0.2978 |

Neither method alerted during E01 or E02. Both scored all 72 positions in every six-hour lead window, with 200–288 of 288 scored bins over the 24-hour windows. Each eligible bin has at least 240 seconds of observed intervals. The directional maximum produced 25 unmatched activations over 2,709.13 outside hours; EWMA produced 33 over 2,659.64 outside hours. Unmatched rates measure review burden because faults can be absent from the reports. Neither detector met the protocol's joint benchmark. [Machine-readable results](v1-retrospective.json)

## Desktop and software verification

- The [native Power BI project](../bi/MetroReliability.pbip) reopened in Power BI Desktop from a clean, parameterized copy. Five import partitions refreshed, and 13 totals plus three date-filtered measures matched the reconciled references. [PBIP evidence](pbip-verification.json)
- CSV and PDF hashes remained stable. The full source and observation-level analysis stay local. [Source and ETL evidence](validation-v0.16.0.md)
- Local and public browser checks at 390 and 1280 px covered automatic replay, playback, seeking, data imports, and rejection of altered reference bytes. [Browser checks](browser-checks-v1.txt)

- All 53 automated tests passed locally and in CI. The Pages deployment served five byte-matched files, and the public repository matched the verified README, validation report and PBIP at the deployment commit. [CI run](https://github.com/GustavMachine/metroreliability/actions/runs/47618209802) · [Pages deployment](https://github.com/GustavMachine/metroreliability/actions/runs/47618361357)

[Reproduction](../docs/reproduce.md) · [Acceptance gates](../docs/acceptance.md)
