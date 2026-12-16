<div align="center">

# Cedar River Flood Susceptibility
## Automated Mapping with LightGBM and Open GIS Data

### SEES 3050 Final Project — University of Iowa

<p>
  <a href="https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm">
    <img src="https://img.shields.io/badge/Launch-Live%20GEE%20App-2E7D32?style=for-the-badge&logo=googleearth&logoColor=white" alt="Launch Live Google Earth Engine App">
  </a>
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-1565C0?style=for-the-badge" alt="MIT License">
  </a>
</p>

<p>
  <img src="https://img.shields.io/badge/Inventory-Sentinel--1%20SAR-6A1B9A?style=flat-square" alt="Sentinel-1 SAR inventory">
  <img src="https://img.shields.io/badge/Resolution-30%20m-C62828?style=flat-square" alt="30 metre resolution">
  <img src="https://img.shields.io/badge/Platform-Google%20Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white" alt="Google Colab">
  <img src="https://img.shields.io/badge/Language-Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

<p>
  <img src="https://img.shields.io/badge/Model-LightGBM-00796B?style=flat-square" alt="LightGBM">
  <img src="https://img.shields.io/badge/Validation-25%20km%20Spatial%20Blocks-00796B?style=flat-square" alt="Spatial block validation">
  <img src="https://img.shields.io/badge/ROC--AUC-0.913-00796B?style=flat-square" alt="ROC-AUC 0.913">
  <img src="https://img.shields.io/badge/Basin-6%20HUC8%20Subwatersheds-00796B?style=flat-square" alt="Six HUC8 subwatersheds">
</p>

**A reproducible GIS workflow that learns where flooding has been observed in the Cedar River Basin
and maps relative flood susceptibility at 30 m — from satellite inventory to a web-ready raster.**

</div>

## Flood Susceptibility Map

<p align="center">
  <img src="./assets/susceptibility_map.svg" alt="Cedar River Basin flood susceptibility map classified by Jenks natural breaks" width="78%">
</p>

<p align="center">
  <sub>
    Flood susceptibility map of the Cedar River Basin (LightGBM, 30 m), classified into five
    classes by Jenks natural breaks (0.000–0.068, 0.068–0.220, 0.220–0.450, 0.450–0.736,
    0.736–1.000). Very low covers 79% of the basin; High and Very high together cover about 7%,
    concentrated in flat valley bottoms along drainage lines. Black lines are the basin and
    HUC8 subwatershed boundaries. This is a relative susceptibility score, not a flood
    probability or depth. The full raster is in the Drive OUTPUT folder and is hosted
    as a <a href="https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm">live Google Earth Engine app</a>.
  </sub>
</p>

---

## Quick Access

| Resource | Link |
|---|---|
| **Live Google Earth Engine App** | [Launch the app](https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm) |
| **Colab Notebook (Run All)** | [`notebook/SEES3050_Cedar_Flood_LightGBM.ipynb`](./notebook/SEES3050_Cedar_Flood_LightGBM.ipynb) |
| **Input Dataset (Google Drive)** | [Caglar_SEES / INPUT](https://drive.google.com/drive/folders/14T781LqROhclf3pars3oPs3dE7HpR3y4) |
| **Outputs (Google Drive)** | [Caglar_SEES / OUTPUT](https://drive.google.com/drive/folders/1q5oZLZS3siKUHG-TVm2Me7ytZrkB81aO) |
| **Google Earth Engine App Script** | [`gee/gee_app.js`](./gee/gee_app.js) |
| **Results Tables** | [`output/`](./output/) |
| **License** | [MIT License](./LICENSE) |

---

## Study Area

The study area is the **Cedar River Basin** in Iowa and southern Minnesota — six eight-digit
hydrologic unit code (HUC8) subwatersheds from the Watershed Boundary Dataset (WBD):
Upper Cedar, Shell Rock, Winnebago, West Fork Cedar, Middle Cedar, and Lower Cedar.
The boundaries are WBD hydrologic unit polygons, not DEM-delineated catchments.
This is the full six-HUC8 basin, slightly larger than the area upstream of the
Cedar Rapids gage (05464500) named in my proposal.

All rasters share one aligned grid: **30 m, EPSG:32615** (WGS 84 / Universal Transverse
Mercator zone 15N), 8,643 × 9,950 cells, **22,517,332 valid basin cells**.

---

## Flood Conditioning Factors

Nine GIS flood-conditioning factors, stored as ten aligned rasters.
**Precipitation is deliberately excluded**: this is a terrain/vegetation/proximity
susceptibility workflow, not a rainfall study (rainfall products belong to my
separate precipitation research, from which only the aligned factor stack is reused). (aspect is split into
northness and eastness so the model never sees the 0°/360° discontinuity).
These are the factors most consistently used in the flood susceptibility literature —
terrain position and wetness, vegetation cover, and proximity to drainage and roads.

| # | Factor | Source used in this project |
|---|---|---|
| 1 | Elevation | Copernicus GLO-30 digital surface model (DSM) |
| 2 | Slope | Derived from the digital elevation model (DEM), WhiteboxTools on a filled DEM |
| 3 | Aspect (northness / eastness) | Cosine / sine of DEM aspect |
| 4 | Profile curvature | Derived from the DEM |
| 5 | Topographic Wetness Index (TWI) | Derived from the DEM, D8 flow accumulation |
| 6 | Normalized Difference Vegetation Index (NDVI) | Landsat 8 Collection 2 Level-2, June–August median 2013–2016 (pre-flood) |
| 7 | Distance to river | U.S. Geological Survey (USGS) National Hydrography Dataset Plus High Resolution (NHDPlus HR) |
| 8 | Distance to drainage | HydroRIVERS v1.0 (HydroSHEDS), downloaded 2026-12-07 |
| 9 | Distance to roads | U.S. Census Bureau TIGER/Line 2024 roads |
| — | Flood inventory (labels) | Sentinel-1 radiometrically terrain-corrected (RTC) imagery via Microsoft Planetary Computer; Sep 2016, Sep 2018, Mar 2019 |
| — | Subwatershed boundaries | Watershed Boundary Dataset (WBD) HUC8 polygons |

<p align="center">
  <img src="./assets/predictor_snapshots.svg" alt="Predictor snapshots from the aligned 30 m stack" width="100%">
</p>

<p align="center">
  <sub>Six of the nine conditioning factors. Full audit — dimensions, valid cells, min/median/max — in <a href="./output/raster_audit.csv">output/raster_audit.csv</a>.</sub>
</p>

### An honest note on sources

My proposal named the Forest And Buildings removed Copernicus DEM (FABDEM), EPSG:26915,
and OpenStreetMap (OSM) roads. The ready dataset reuses the aligned stack from my separate
precipitation study instead: Copernicus GLO-30 (not FABDEM), EPSG:32615 (WGS 84 datum rather
than NAD83; same UTM zone 15N, distances still in metres), NHDPlus HR for distance to river,
HydroRIVERS for distance to drainage, and Census TIGER/Line 2024 for roads.
The factor meanings are unchanged; I document the actual sources rather than the planned ones.

### What I reused, and what this project produced

| Reused from my research | Produced in this project |
|---|---|
| Sentinel-1 flood inventory (10,541 locations) | Spatial-block evaluation design and code |
| Aligned 30 m conditioning-factor stack | LightGBM + three baseline models, identical folds |
| Basin and HUC8 boundaries | 30 m susceptibility raster (GEE-ready GeoTIFF) |
|  | Confusion matrix, block-size sensitivity check |
|  | Subwatershed summary and GEE app script |

---

## Workflow

<p align="center">
  <img src="./assets/workflow.svg" alt="Automated GIS and machine-learning workflow" width="100%">
</p>

<p align="center">
  <sub>Inputs (left) → seven processing stages with parameters (centre) → intermediate and final products (right), tagged by objective. One notebook, Run All.</sub>
</p>

1. **Audit the inputs** — dimensions, cell size, valid cells, and value ranges for every raster, before any modelling.
2. **Sample the inventory** — extract the nine factors at 10,541 labelled locations (10,540 modelled; one point falls on nodata).
3. **Split by space, not by chance** — 25 km spatial blocks assigned to 5 folds, so training and test locations are geographically separated.
4. **Train four models** — LightGBM, logistic regression, frequency-ratio index, and the null model, all on identical folds.
5. **Evaluate out-of-fold** — ROC-AUC, average precision, precision, recall, F1, and a confusion matrix at a Youden-J threshold.
6. **Predict the basin** — apply the trained model tile by tile to produce the 30 m susceptibility raster.
7. **Summarise by subwatershed** — mean score and share of area above threshold for each of the six HUC8 units.

---

## Project Overview

I built this project for **SEES 3050** at the University of Iowa. My question was simple:
can an automated, fully scripted GIS workflow reproduce a credible flood susceptibility map
for the Cedar River Basin — and how well does it hold up when it is tested on places
the model has never seen?

I reused the Sentinel-1 flood inventory from my own research: **3,127 observed flood locations
and 7,414 non-flood locations** from three events (September 2016, September 2018, March 2019).
On top of that inventory I trained a **Light Gradient Boosting Machine (LightGBM)** model on
nine GIS flood-conditioning factors — **no precipitation variable is used in this
project** — evaluated it with **spatial block cross-validation** rather
than a random split, and compared it against three baselines: logistic regression, a classical
frequency-ratio GIS index, and a null (majority-class) model.

The emphasis of this project is the **GIS workflow**, not model tuning. The LightGBM settings
are fixed and documented, the whole pipeline runs from a single notebook, and every output —
map, metrics, tables — is regenerated by code.

### Headline result

| Model | ROC-AUC | Average precision | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| **LightGBM** | **0.913** | **0.803** | **0.672** | 0.860 | **0.755** |
| Logistic regression (baseline) | 0.880 | 0.732 | 0.604 | 0.857 | 0.708 |
| Frequency-ratio index (GIS baseline) | 0.883 | 0.757 | 0.631 | 0.813 | 0.711 |
| Null / majority (baseline) | 0.500 | 0.297 | 0.000 | 0.000 | 0.000 |

*Spatially held-out evaluation: 25 km blocks, 52 blocks, 5 folds, seed 42.
Comparison metric stated in advance: Receiver Operating Characteristic Area Under the Curve
(ROC-AUC) primary, average precision secondary.*

<p align="center">
  <img src="./assets/metrics.svg" alt="Spatially held-out performance of LightGBM against three baselines" width="100%">
</p>

---

## Method in Brief

**Why spatial blocks?** A random train/test split lets nearby, almost identical locations
fall on both sides, which inflates accuracy. Holding out whole 25 km blocks is a stricter,
more honest test of how the map generalises to unmapped places.

**Why LightGBM?** Gradient-boosted trees handle mixed, correlated GIS predictors well and
need little preprocessing; LightGBM (Ke et al., 2017) is fast enough to predict
22.5 million cells in a Colab session. I kept the settings fixed — 400 trees, learning
rate 0.05, 31 leaves — because this project is about the workflow, not a tuning contest.

**Threshold.** Scores are converted to a flood / non-flood call at the Youden-J threshold
on out-of-fold predictions:

$$
J = \text{sensitivity} + \text{specificity} - 1, \qquad t^* = 0.077
$$

**Sensitivity check.** Repeating the evaluation with 50 km blocks (20 blocks, stricter
separation) moves LightGBM ROC-AUC only from 0.913 to 0.906 — the conclusion is not an
artefact of the 25 km block size. Full results in
[`output/block_size_sensitivity.csv`](./output/block_size_sensitivity.csv).

---

## Results

### Confusion matrix and factor importance

<p align="center">
  <img src="./assets/confusion_importance.svg" alt="LightGBM confusion matrix and permutation importance" width="100%">
</p>

At the 0.077 threshold the model catches **2,689 of 3,127 observed flood locations (86.0%)**
and misses 438, at the cost of 1,310 false alarms. Permutation importance ranks
**slope > elevation > distance to drainage > NDVI** — flat, low, near-drainage terrain
is what the model has learned to call susceptible, which matches how flooding actually
behaves in this basin. Aspect contributes almost nothing.

### Subwatershed summary

<p align="center">
  <img src="./assets/hero_subwatershed_map.svg" alt="Share of each subwatershed above the LightGBM susceptibility threshold" width="92%">
</p>

<p align="center">
  <sub>Share of each HUC8 subwatershed above the model threshold (0.077), with observed Sentinel-1 flood locations.</sub>
</p>

<p align="center">
  <img src="./assets/subwatershed_bars.svg" alt="Share of each subwatershed above the susceptibility threshold" width="88%">
</p>

| HUC8 | Subwatershed | Area (km²) | Mean score | % above threshold |
|---|---|---:|---:|---:|
| 07080203 | Winnebago | 1,781 | 0.126 | 26.5% |
| 07080201 | Upper Cedar | 4,359 | 0.093 | 23.7% |
| 07080202 | Shell Rock | 2,796 | 0.098 | 20.8% |
| 07080206 | Lower Cedar | 2,845 | 0.088 | 18.2% |
| 07080204 | West Fork Cedar | 2,229 | 0.076 | 17.8% |
| 07080205 | Middle Cedar | 6,255 | 0.067 | 16.1% |

High susceptibility concentrates in flat valley bottoms along drainage lines.
The northern subwatersheds (Winnebago, Upper Cedar) carry the largest susceptible shares.

---

## Google Earth Engine App

The final LightGBM raster is **Google Earth Engine (GEE)-ready**: single-band float32
score 0–1, EPSG:32615, 30 m, nodata −9999, deflate-compressed (~37 MB), plus a classified
uint8 version for easy styling. Both are in the
[Drive OUTPUT folder](https://drive.google.com/drive/folders/1q5oZLZS3siKUHG-TVm2Me7ytZrkB81aO) —
rasters of this size do not belong in a Git repository.

I host the map myself as a live GEE app: **[Launch the Cedar River Flood
Susceptibility app](https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm)**. The ready-to-paste script is
[`gee/gee_app.js`](./gee/gee_app.js): upload the GeoTIFF as an Earth Engine asset,
replace the single `ASSET_ID` line, run, and publish. The app already includes the
susceptibility layer, a toggleable at/above-threshold layer, legend, and an info panel.

> **Live app:** [https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm](https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm)

---

## Run It Yourself

1. Open [`notebook/SEES3050_Cedar_Flood_LightGBM.ipynb`](./notebook/SEES3050_Cedar_Flood_LightGBM.ipynb) in Google Colab.
2. The notebook mounts Google Drive and reads the ready dataset from the
   [INPUT folder](https://drive.google.com/drive/folders/14T781LqROhclf3pars3oPs3dE7HpR3y4)
   (nine factors, inventory, boundaries — see [`input/README_INPUT.md`](./input/README_INPUT.md)).
3. **Run All.** The notebook audits the inputs, builds samples, evaluates all four models
   on spatial blocks, predicts the 30 m map tile by tile, and writes every output table
   and figure. Saved outputs are already in the notebook, so results are visible before running.
4. Seed (42), fixed model settings, threshold rule, and software versions are recorded in
   [`output/run_config.json`](./output/run_config.json); step timings in
   [`output/processing_log.txt`](./output/processing_log.txt).

No ArcGIS account is needed — the core workflow is open-source Python
(rasterio, scikit-learn, LightGBM). Publishing the outputs as ArcGIS hosted layers with the
[ArcGIS API for Python](https://developers.arcgis.com/python/) is an optional extra.

---

## Repository Structure

```text
Cedar-River-Flood-Susceptibility-LightGBM/
├── README.md                  <- this page
├── LICENSE                    <- MIT
├── assets/                    <- figures used in this README
├── notebook/
│   └── SEES3050_Cedar_Flood_LightGBM.ipynb   <- single Colab notebook, Run All
├── input/
│   ├── README_INPUT.md        <- dataset documentation and honest source notes
│   └── flood_inventory_points.csv            <- 10,541 labelled locations
├── output/
│   ├── README_OUTPUT.md       <- short report against the project objectives
│   ├── model_metrics_spatial_cv.csv
│   ├── confusion_matrix.csv
│   ├── block_size_sensitivity.csv
│   ├── permutation_importance.csv
│   ├── subwatershed_summary.csv
│   ├── raster_audit.csv
│   ├── predictor_correlations_spearman.csv
│   ├── run_config.json
│   └── processing_log.txt
└── gee/
    └── gee_app.js             <- ready-to-paste GEE app script
```

Large rasters (input stack, final susceptibility GeoTIFF) live in Google Drive —
[INPUT](https://drive.google.com/drive/folders/14T781LqROhclf3pars3oPs3dE7HpR3y4) and
[OUTPUT](https://drive.google.com/drive/folders/1q5oZLZS3siKUHG-TVm2Me7ytZrkB81aO) —
not in this repository.

---

## Limitations

- This is a **relative susceptibility score**, not a flood probability, depth, or timing forecast. Scores are not calibrated probabilities.
- Synthetic-aperture radar (SAR) misses flooding under dense vegetation and in built-up areas; the inventory is a detected extent, not a complete one.
- Northern non-flood coverage is thinner because of a March 2019 coverage gap.
- NDVI is a 2013–2016 pre-flood baseline and roads are 2024, so the stack mixes reference years.
- One basin, one inventory: transfer to other basins would need local validation.

---

## References

- Ke, G., Meng, Q., Finley, T., et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems 30*.
- Tehrany, M. S., Pradhan, B., & Jebur, M. N. (2014). Flood susceptibility mapping using a novel ensemble weights-of-evidence and support vector machine models in GIS. *Journal of Hydrology*, 512, 332–343.
- Arabameri, A., Rezaei, K., Pourghasemi, H. R., Lee, S., & Yamani, M. (2019). GIS-based bivariate statistical techniques for landslide susceptibility mapping. *Catena* — frequency-ratio family of GIS index methods.
- Bui, D. T., Tsangaratos, P., Ngo, P.-T. T., Pham, T. D., & Pham, B. T. (2020). Flash flood susceptibility modeling using an optimized fuzzy rule based feature selection technique and tree based ensemble methods. *Science of the Total Environment*, 701, 134697.
- Lehner, B., Verdin, K., & Jarvis, A. (2008). New global hydrography derived from spaceborne elevation data. *Eos*, 89(10), 93–94. (HydroSHEDS / HydroRIVERS)
- Copernicus DEM — Global and European Digital Elevation Models (GLO-30). European Space Agency.
- U.S. Geological Survey, National Hydrography Dataset Plus High Resolution (NHDPlus HR).
- U.S. Census Bureau, TIGER/Line Shapefiles 2024.

---

## Author

**Mirza Md Tasnim Mukarram**
Doctoral Researcher, University of Iowa
Flood susceptibility · urban flood risk · remote sensing · radar precipitation · machine learning for disaster resilience

- GitHub: [@Mirza9003](https://github.com/Mirza9003)
- Portfolio: [mirza9003.github.io](https://mirza9003.github.io/)

## License

Released under the [MIT License](./LICENSE). Input datasets remain under their original
providers' terms; see [`input/README_INPUT.md`](./input/README_INPUT.md).
