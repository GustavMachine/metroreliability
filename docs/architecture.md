# Architecture and evidence

```mermaid
flowchart TD
 A[Local UCI MetroPT-3 export] --> B[Source SHA-256]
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
 D --> M[Chronological directional and EWMA comparison]
 J --> L[Excel and native Power BI project]
```

| Skill | Inspectable evidence |
|---|---|
| Instrumentation and physical reasoning | `src/cycles.py`, `docs/F02.md` |
| Data engineering and SQL | `src/prepare.py`, `src/export_bi.py` |
| Statistical monitoring | `src/monitor.py`, `src/calibration.py` |
| Experimental design | `src/validation.py`, `src/experiment.py` |
| Business intelligence | `bi/`, `docs/F06.md` |
| Software quality | `tests/`, `.github/workflows/` |

The historical implementation was verified on MetroPT-3. See the [v1.0.0 validation report](../reports/validation-v1.0.0.md) for event-level results and the scope of the replay and native Power BI project.
