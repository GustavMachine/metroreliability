# MetroReliability | Industrial asset monitoring

**v0.16.0 — validated locally and published.** Historical railway air production unit replay, condition assessment and maintenance analytics.

- [Study results](reports/validation-v0.16.0.md)
- [Reproduce the local run](docs/reproduce.md)
- [Acceptance gates](docs/acceptance.md)
- [Public historical console](https://gustavmachine.github.io/metroreliability/)

All 1,516,948 source observations reconciled through SQLite and BI. None of the evaluated policies produced an alert before a reported episode start. The physical rule and exploratory k-means method generated some alerts after reported starts, with higher unmatched alert rates than the statistical methods.

Dataset attribution: Davari, N., Veloso, B., Ribeiro, R., & Gama, J. (2021). [MetroPT-3 Dataset](https://doi.org/10.24432/C5VW3R). UCI Machine Learning Repository, CC BY 4.0. The event register normalizes duplicate report IDs and preserves the conflicting maintenance date. Raw data and generated observation-level outputs are excluded from the release.
