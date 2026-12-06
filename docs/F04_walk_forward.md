# Episode walk-forward (candidate)
Call `src.validation.walk_forward` on the state-annotated frame returned by `src.cycles.analyze`. Supply reviewed event timestamps, features, calibration duration, lead duration, maximum gap and a predeclared list of policies (quantile and persistence_s). Each fold fits strictly before its calibration interval; known episode/lead windows are excluded from historical fitting. The held-out window includes the endpoint solely for coverage accounting. No automatic winner selection. Earlier episode labels are assumed available retrospectively; this is not a prospective trial. Episode windows alone cannot estimate background false-alarm rates. Use the continuous held-out pipeline for unmatched alerts per observed hour. Costs are hypothetical, not savings. Missing scores interrupt persistence and reduce coverage.

## Inspection hypotheses (not diagnoses)
| Signal pattern | Hypothesis | Inspection |
|---|---|---|
| Slower reservoir pressure rise under load | Leakage or reduced compressor capacity | Check pneumatic circuit and compressor performance |
| Elevated oil temperature at comparable load | Cooling or lubrication issue | Inspect cooling and oil system per manufacturer |
| Increased current at comparable state | Increased mechanical or electrical load | Inspect electrical supply and mechanical condition |
| Missing or inconsistent signals | Instrumentation/data issue | Check sensor and acquisition chain |

The configured pipeline exports the experiment JSON and CSV. See the v0.16.0 validation report for the original-data results. No safety or maintenance decision should be automated from these outputs.
