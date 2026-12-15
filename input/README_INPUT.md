# INPUT — final ready dataset (SEES 3050)

Nine flood-conditioning factors as ten aligned rasters (aspect = northness + eastness),
30 m, EPSG:32615 (WGS 84 / Universal Transverse Mercator zone 15N), 8643 × 9950 cells,
nodata = -32768, stored as scaled 16-bit integers (physical value = stored / scale;
scale is in each file's tags and in the notebook). Valid basin cells: 22,517,332.
The rectangle outside the basin is nodata, so "missing % of rectangle" in the audit
is mostly outside-basin area, not missing data inside the basin.

| File | Factor | Actual source used |
|---|---|---|
| 01_elevation_m.tif | Elevation | Copernicus GLO-30 digital surface model (DSM) |
| 02_slope_deg.tif | Slope | Derived from the digital elevation model (DEM), WhiteboxTools on filled DEM |
| 03/04 aspect | Aspect northness/eastness | cos/sin of aspect from DEM |
| 05_profile_curvature.tif | Profile curvature | Derived from DEM |
| 06_twi.tif | Topographic Wetness Index (TWI) | Derived from DEM, D8 flow accumulation |
| 07_ndvi.tif | Normalized Difference Vegetation Index (NDVI) | Landsat 8 Collection 2 Level-2, June–August median 2013–2016 (pre-flood) |
| 08_distance_to_river_m.tif | Distance to river | United States Geological Survey (USGS) National Hydrography Dataset Plus High Resolution (NHDPlus HR) |
| 09_distance_to_drainage_m.tif | Distance to drainage | HydroRIVERS v1.0 (HydroSHEDS), downloaded 2026-12-07; Euclidean distance on the 30 m grid |
| 10_distance_to_roads_m.tif | Distance to roads | United States Census Bureau TIGER/Line 2024 roads |

## Honest differences from the proposal
The proposal named the Forest And Buildings removed Copernicus DEM (FABDEM),
EPSG:26915, HydroRIVERS mainstem distance, and OpenStreetMap (OSM) roads.
The ready dataset reuses the aligned stack from Mirza's separate precipitation
study instead: Copernicus GLO-30 (not FABDEM), EPSG:32615 (WGS 84 datum rather
than NAD83; same UTM zone 15N, distances still in metres), NHDPlus HR for
distance to river, HydroRIVERS for distance to drainage, and Census TIGER/Line
2024 for roads (dated extract, not OSM). Factor meanings are unchanged.

## Flood inventory (labels)
`flood_inventory_points.csv`: 10,541 labelled locations (3,127 flood, 7,414 non-flood)
from Sentinel-1 radar flood mapping (Microsoft Planetary Computer, Sentinel-1
radiometrically terrain-corrected) for three observed events: September 2016,
September 2018, March 2019. Flood = observed inundation in at least one event;
non-flood = dry in all covered events, slope ≤ 5°, not permanent water,
>100 m from observed flooding. Columns include coordinates, eight-digit
hydrologic unit code (HUC8), spatial block, fold, and per-event observation flags.

## Boundaries
`basin_boundary.geojson` and `subwatersheds_huc8.geojson`: six HUC8 subwatersheds
(Upper Cedar, Shell Rock, Winnebago, West Fork Cedar, Middle Cedar, Lower Cedar)
from the Watershed Boundary Dataset (WBD) hydrologic unit polygons — not
DEM-delineated. Note: this is the full six-HUC8 basin, slightly larger than the
proposal's upstream-of-Cedar-Rapids gage 05464500 area.
