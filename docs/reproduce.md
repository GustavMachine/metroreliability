# Reproduce MetroReliability

Run from the project root with Python 3.12. The original CSV and PDF sit one directory above it. The reference environment matches the archived study, while CI also tests the compatible versions in `requirements.txt`.

```sh
python -m pip install pandas==3.0.1 numpy==2.3.5
python -m unittest discover -s tests -v
python -m src.pipeline "../MetroPT3(AirCompressor).csv" --config config/metropt3-study.json --out data/integration
python -m src.study data/integration
python -m src.study_kmeans data/integration
python -m src.retrospective data/integration --out data/integration/retrospective-reproduced.json
```

The pipeline requires a new output directory. For repeat runs, choose an unused directory under `data/` and use it consistently in the follow-up commands. Compare the alternative output against [the committed results](../reports/v1-retrospective.json). [Source audit and hashes](../reports/validation-v0.16.0.md)

## Historical replay

Open the [public console](https://gustavmachine.github.io/metroreliability/) or run `python -m http.server 8000 --directory dashboard` and open `http://localhost:8000`. HTTP serving enables automatic digest verification of the bundled replay. To reproduce the excerpt without overwriting the public asset:

```sh
python -m src.export_dashboard data/integration/etl/asset.sqlite "2020-02-01 01:00:00" "2020-02-01 02:30:00" data/integration/replay-reproduced.json
```

The reference SHA-256 is `13010edd6d3c1e6c6c006027eec725a87c7e29ac534c07cb547813320043b80e`. The console also accepts `historical.json`, `condition.json`, and `walk_forward.json` from the configured run.

## Native Power BI and Excel

Copy `bi/MetroReliability.pbip` with its sibling `MetroReliability.Report` and `MetroReliability.SemanticModel` folders to a writable local location. Keep all three together. In the copied semantic model, edit `definition/expressions.tmdl` and set `ExportFolder` to the absolute path of the generated BI export directory. Open the copied PBIP in Power BI Desktop and use **Home → Refresh**. The project stores definitions and uses local CSV imports. [BI reconciliation](F06.md) · [Microsoft PBIP format](https://learn.microsoft.com/power-bi/developer/projects/projects-overview)

## Publication

The Pages workflow publishes the dashboard directory, whose only bundled data file is the 545-row reference replay. The full dataset and generated analyses stay local. CI acquires a fresh publisher archive only through an explicit manual dispatch with the reacquisition option enabled.
