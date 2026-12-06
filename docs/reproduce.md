# Reproduce the local study

Run from the project root. The original CSV and PDF sit one directory above it. The following reference environment matches the v0.16.0 evidence. Existing CI uses the separate pins in `requirements.txt`.

```sh
python -m pip install pandas==3.0.1 numpy==2.3.5
python -m unittest discover -s tests -v
python -m src.pipeline "../MetroPT3(AirCompressor).csv" --config config/metropt3-study.json --out data/integration
python -m src.study data/integration
python -m src.study_kmeans data/integration
```

Use Python 3.12. The integrated pipeline requires a new output directory. For repeat runs, choose another directory under `data/` and pass it to both study modules. The recorded hashes are in the [validation report](../reports/validation-v0.16.0.md).

## Replay

Open `dashboard/index.html` in a browser and import `historical.json`, `condition.json` and `walk_forward.json` from the run directory. The historical and condition plots show bounded excerpts. Alert lists and episode evaluations cover their full reported scopes.

## BI

The run writes importable facts under `data/integration/bi/`. See [BI model and reconciliation](F06.md) for the Power BI model definition, Excel template and verification records.

## Publication

The v0.16.0 console is live on [GitHub Pages](https://gustavmachine.github.io/metroreliability/).

The Pages workflow publishes `dashboard/` only. Set the repository's Pages source to GitHub Actions, run **Publish historical console**, and verify the resulting public URL. The console opens in an empty state and accepts local report files.
