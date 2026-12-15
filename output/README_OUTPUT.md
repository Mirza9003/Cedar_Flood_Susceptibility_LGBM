# OUTPUT — short report (SEES 3050)

## Objective 1 — Prepare the predictors
All ten rasters share one aligned 30 m grid (EPSG:32615, 8643 x 9950,
22,517,332 valid basin cells; NDVI 22,516,545). Inspection was done, not planned:
see `raster_audit.csv` (dimensions, cell size, valid cells, min/median/max) and
`predictor_preview.png`. Nodata is mostly the rectangle outside the basin.
Predictor correlations were inspected (`predictor_correlations_spearman.csv`,
`predictor_correlations_heatmap.png`): strongest Spearman pairs are slope_deg vs twi: -0.74; profile_curvature vs twi: -0.26; slope_deg vs distance_to_drainage_m: +0.23; distance_to_river_m vs distance_to_drainage_m: +0.23.
The one strong pair, slope vs TWI, is expected because TWI is derived using
slope; every other pair is weak (|rho| <= 0.26). All nine factors (ten columns)
were kept as proposed: LightGBM tolerates correlated inputs, and permutation
importance shows slope and TWI contribute very differently.

Samples: 10,541 inventory locations, 10,540 modelled samples
(1 non-flood point dropped: all predictor rasters are nodata
at that location).

## Objective 2 — Evaluate the model (spatially held out)
25 km spatial blocks, 52 blocks, 5 folds, seed 42. Comparison metric stated in
advance: Receiver Operating Characteristic Area Under the Curve (ROC-AUC) primary,
average precision secondary. Minimal tuning (fixed Light Gradient Boosting
Machine, LightGBM, settings) because the course emphasis is the GIS workflow.

| Model | ROC-AUC | Avg. precision | Precision | Recall | F1 |
|---|---|---|---|---|---|
| LightGBM | 0.913 | 0.803 | 0.672 | 0.860 | 0.755 |
| Logistic regression (baseline) | 0.880 | 0.732 | 0.604 | 0.857 | 0.708 |
| Frequency-ratio index (GIS baseline) | 0.883 | 0.757 | 0.631 | 0.813 | 0.711 |
| Null/majority (baseline) | 0.500 | 0.297 | 0.000 | 0.000 | 0.000 |

Threshold 0.077 (Youden J on out-of-fold predictions). See
`model_metrics_spatial_cv.csv` and `roc_curves.png`.

### Confusion matrix (LightGBM, out-of-fold, threshold 0.077)
|  | Predicted non-flood | Predicted flood |
|---|---|---|
| Actual non-flood | 6,103 (true negative) | 1,310 (false positive) |
| Actual flood | 438 (false negative) | 2,689 (true positive) |

Full table for all four models: `confusion_matrix.csv`; figure:
`confusion_matrix.png`. Each baseline uses its own Youden threshold there.

### Larger-block sensitivity check (proposal risks section)
Repeating the evaluation with 50 km blocks (20 blocks instead of
52, same seed/fold logic, stricter spatial separation):
LightGBM ROC-AUC 0.913 (25 km) -> 0.906 (50 km),
average precision 0.803 -> 0.797,
F1 0.755 -> 0.743;
logistic ROC-AUC 0.880 -> 0.882.
LightGBM drops only slightly under the stricter separation and stays clearly
above the logistic baseline, so the headline conclusion is not an artefact of
the 25 km block size. Full results: `block_size_sensitivity.csv`.

## Objective 3 — Interpret the spatial pattern
Permutation importance (held-out fold): slope > elevation > distance to
drainage > Normalized Difference Vegetation Index (NDVI) > distance to roads >
curvature, distance to river > Topographic Wetness Index (TWI) > aspect.
High susceptibility concentrates in flat valley bottoms along drainage lines.
Subwatershed share above threshold is highest in Winnebago (26.5%)
and lowest in Middle Cedar (16.1%): `subwatershed_summary.csv`,
`susceptibility_and_inventory_map.png`.

## Files
- `flood_susceptibility_lightgbm.tif` — **Google Earth Engine (GEE)-ready**:
  single-band float32 score 0-1 (3 decimal places), EPSG:32615, 30 m,
  nodata -9999, deflate-compressed, ~37 MB.
- `flood_susceptibility_classified.tif` — uint8 classes 1-6 for easy GEE styling.
- `gee_app.js` — ready-to-paste GEE app script (edit only the ASSET_ID line).
- `raster_audit.csv`, `predictor_preview.png`,
  `predictor_correlations_spearman.csv`, `predictor_correlations_heatmap.png`,
  `samples_with_predictors.csv`, `model_metrics_spatial_cv.csv`,
  `confusion_matrix.csv`, `confusion_matrix.png`, `block_size_sensitivity.csv`,
  `roc_curves.png`, `permutation_importance.csv`, `permutation_importance.png`,
  `subwatershed_summary.csv`, `susceptibility_and_inventory_map.png`,
  `workflow_diagram.png`, `lightgbm_model.txt`, `run_config.json`,
  `processing_log.txt`, `README_OUTPUT.md`.

## GEE upload / hosting (Mirza hosts himself)
1. GEE Code Editor -> Assets -> New -> Image upload -> select
   `flood_susceptibility_lightgbm.tif`.
2. Wait for ingestion; the asset keeps EPSG:32615 / 30 m / nodata -9999.
3. Open `gee_app.js`, paste it into the Code Editor, and replace only the
   marked ASSET_ID line with your asset ID (projects/<project>/assets/<asset>).
4. Run it: susceptibility layer, toggleable at/above-threshold layer
   (0.077), legend, and info panel are already built in.
5. Publish via Apps -> New App. No re-projection needed; GEE handles display.

Optional: publish as ArcGIS hosted layers with the ArcGIS API for Python
(https://developers.arcgis.com/python/). Not required to run the project.

## Reproducibility
Seed 42, fixed LightGBM settings, threshold rule, software versions and run
timestamps are in `run_config.json`; step timings and counts are in
`processing_log.txt`. Python 3.12.3, LightGBM 4.7.0,
scikit-learn 1.9.1, rasterio 1.5.2 (full list in run_config.json).

## Limitations
Relative susceptibility only — not depth, timing, or annual probability.
Northern non-flood coverage is thinner (March 2019 coverage gap). NDVI is
2013-2016, roads are 2024. Scores are not calibrated probabilities.
Actual sources differ from the proposal (Copernicus GLO-30 not FABDEM,
EPSG:32615 not EPSG:26915, Census roads not OpenStreetMap) — see INPUT README.
