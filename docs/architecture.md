# Architecture and evidence

```mermaid
flowchart TD
 A[UCI MetroPT-3 archive] --> B[Acquisition and SHA-256]
 B --> C[Audit and human review]
 C --> D[ETL and SQLite]
 D --> E[State and cycle analysis]
 E --> F[Robust and multivariate scores]
 F --> G[State-specific calibration]
 G --> H[Persistent alerts and episode evaluation]
 H --> I[Walk-forward policy comparison]
 D --> J[Hourly BI facts]
 H --> J
 I --> K[Historical web console]
 D --> K
 J --> L[Excel and Power BI]
```

| Skill | Inspectable evidence |
|---|---|
| Instrumentation and physical reasoning | `src/cycles.py`, `docs/F02.md` |
| Data engineering and SQL | `src/prepare.py`, `src/export_bi.py` |
| Statistical monitoring | `src/monitor.py`, `src/calibration.py` |
| Experimental design | `src/validation.py`, `src/experiment.py` |
| Business intelligence | `bi/`, `docs/F06.md` |
| Software quality | `tests/`, `.github/workflows/` |

The architecture is implemented in candidate form. Original-data execution and browser acceptance are not yet demonstrated.
