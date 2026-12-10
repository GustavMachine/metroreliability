# Monitoreo de equipos y mantenimiento industrial

Este proyecto explora cómo utilizar señales históricas de equipos ferroviarios para reconocer comportamientos anómalos y apoyar la revisión de mantenimiento. Preparé una consola de reproducción de señales y reportes de condición.

**[Ver demostración interactiva](https://gustavmachine.github.io/metroreliability/)** · [English / original technical documentation](README.en.md)

## Resultados y alcance

Ningún método anticipó los cuatro episodios reportados. Algunos detectaron anomalías después de su inicio. La capacidad de alerta temprana todavía no está validada.

## Herramientas utilizadas

Análisis de señales, detección de anomalías, Power BI.

## Documentación técnica

A continuación se conserva la documentación original, con sus instrucciones, resultados y limitaciones.

## MetroReliability | Industrial condition monitoring

**v1.0.0**

MetroReliability demonstrates condition monitoring and anomaly detection on historical railway air-production telemetry. It combines signal replay, operating-state estimates, anomaly review, and reproducible maintenance metrics.

The evaluated methods produced **zero alerts before the four reported episodes**. Several methods flagged anomalies after reported starts. Advance-warning performance remains unvalidated.

- [Public replay console](https://gustavmachine.github.io/metroreliability/) opens with a small, verified excerpt of real MetroPT-3 telemetry.
- [Validation report](reports/validation-v1.0.0.md) explains the missed lead windows and compares the frozen alternatives.
- [Native Power BI project](bi/MetroReliability.pbip) provides a condition overview and editable semantic model.
- [Reproduction guide](docs/reproduce.md) covers the original dataset, public replay, and Desktop refresh.

Dataset attribution: Davari, N., Veloso, B., Ribeiro, R., & Gama, J. (2021). [MetroPT-3 Dataset](https://doi.org/10.24432/C5VW3R). UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The bundled excerpt selects six of 15 source channels. Full source data and generated observation-level exports stay local.
