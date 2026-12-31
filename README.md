# Machine-learning prediction of VIIRS active fire detections

Code and results for the article **"Machine-learning prediction of VIIRS active fire detections: spatial block cross-validation and the role of land-cover and topographic features"** by Elif Atalar and İdris Sancaktar (Ondokuz Mayıs University, Samsun, Türkiye).

The analysis classifies NASA FIRMS VIIRS (Suomi-NPP, 375 m) active fire detections in Antalya–Muğla, Türkiye (2012–2024). It uses ERA5-Land weather, MODIS NDVI, SRTM topography, CORINE land cover and human-influence variables. Models are evaluated with a temporal hold-out test (2012–2022 training, 2023–2024 testing). They are also evaluated with grouped cross-validation at the grid-cell level and in 0.5° and 1° spatial blocks. Three negative-sampling designs separate the spatial signal from the temporal signal.

> Citation and DOI: _to be added after publication_
>
> A Turkish version of this file is available in [`README_TR.md`](README_TR.md).

## Contents

| File | Description |
|---|---|
| `Yangin_Makine_Ogrenmesi_Final_v3.ipynb` | Main analysis notebook (Google Colab), 17 sections |
| `gee/1_gee_statik_degiskenler.js` | Per-cell topography, CORINE land cover and distance to settlements (Google Earth Engine) |
| `gee/2_gee_ndvi_zaman_serisi.js` | Per-cell MODIS MOD13Q1 NDVI time series, 2012–2024 |
| `gee/0_era5land_grid_test.js` | Exports the ERA5-Land grid-cell centres (0.1°); FIRMS detections are assigned to these cells (`era5land_20240614_test.csv`) |
| `gee/era5_ornekleri.js` | Adds ERA5-Land values from 6 hours before each event to the FIRMS samples; writes yearly `era5_firms_YYYY.csv` files |
| `gee/modis_capraz_dogrulama.js` | MODIS Terra+Aqua (MOD14A1/MYD14A1) FireMask cross-check at the spatial test points. It records the highest code in the 0.1° cell, same day (`modis_kod_ayni_gun`) and ±1 day (`modis_kod_pm1_gun`). Input: `modis_capraz_dogrulama_noktalari.csv`, uploaded as a GEE asset. The output is used in notebook Section 10 |
| `figures/make_figures.py` | Produces the five figures of the article (Figs. 1–5). Set the figure width with `python make_figures.py --genislik 17` (full page, text ≥ 9 pt; default) or `--genislik 11.5` (single column). Inputs: the per-fold result tables in `sonuclar/`, the FIRMS archive and `TUR_ADM1.geojson` |
| `figures/make_supp.py` | Supplementary figures S1–S2; input: the FIRMS archive |
| `sonuclar/` | Result tables (CSV) produced by the notebook (see below) |

### Result tables (`sonuclar/`)

| File | Content | Notebook section |
|---|---|---|
| `yeni_degisken_kat_sonuclari.csv` | Balanced Accuracy (BA) per fold for each feature set | 13 |
| `yeni_degisken_ablasyon.csv` | Adding / removing variable groups (ablation) | 13 |
| `blok_mekansal_dogrulama.csv` | BA by spatial grouping scale | 12 |
| `ayni_grid_kat_sonuclari.csv`, `ayni_grid_30gun_sonuclari.csv` | BA per fold for the negative-sampling designs | 14 |

File and folder names are in Turkish (*sonuclar* = results, *kat* = fold, *ayni grid* = same cell).

## Data sources

All input data are openly available. The repository does not include raw data.

| Data | Source | Notes |
|---|---|---|
| Active fire detections | NASA FIRMS, VIIRS S-NPP 375 m archive, standard processing | 20 Oct 2012 – 31 Dec 2024; the `type` field is used. Collection 2, downloaded in October 2026, i.e. after FIRMS corrected the `type` field in May 2025 and reprocessed the files |
| Weather | ERA5-Land hourly (`ECMWF/ERA5_LAND/HOURLY`, GEE) | Hourly image 6 hours before the event |
| NDVI | MODIS MOD13Q1 v061 (GEE) | Latest composite ending at least 16 days before the event |
| Land cover | CORINE Land Cover 2018 (GEE) | Held constant for all years |
| Topography | SRTM (GEE) | Elevation, slope, aspect |
| Province boundaries | geoBoundaries ADM1 | Maps and subset analyses only |

## How to run

1. **GEE (weather):** Upload `yangin_model_ornekleri.csv` (notebook Section 2) to GEE as a table asset. Run `gee/era5_ornekleri.js` and start the yearly tasks in the Tasks tab. If too many tasks hit the quota, narrow the loop and run one year at a time.
2. **GEE (static and NDVI variables):** Upload the grid-cell list derived from FIRMS (`yeni_degisken_gridleri.csv`, created before notebook Section 13) as a table asset. In both scripts, replace the `GRID_ASSET` line with your asset path, run them and start the exports in the Tasks tab. Outputs are written to the `GEE_yeni_degiskenler/` folder in Google Drive.
3. **Colab:** Open the notebook, mount Google Drive and choose **Runtime > Run all**. The notebook expects the Drive folders `GEE_era5_model/`, `GEE_era5_test/` and `GEE_yeni_degiskenler/`.
4. **Run time:** About 2–2.5 hours on free Colab. The longest cells are the feature-set comparison in Section 13 (30–60 min) and the nested validation in Section 15. The heavy cell in Section 13 can be skipped if you only need Sections 14 and 15 (see the note at the top of that cell).
5. **Reproducibility:** Randomness is fixed with the `SEED` constant. The reported numbers are saved in the notebook outputs.

## Notebook sections

| Section | Content |
|---|---|
| 1–4 | Setup, FIRMS samples, merging GEE outputs, features |
| 5–8 | Temporal test, spatial distribution, unseen grid cells, retrospective prioritisation |
| 9–10 | Sensitivity analyses, MODIS cross-check |
| 11–12 | Vegetation fires only, block-based spatial validation |
| 13 | Contribution of NDVI, topography, land-cover and human-influence variables; bootstrap confidence intervals |
| 14 | Same-cell temporal contrast (negative-sampling designs, ±30 days) |
| 15 | Hyperparameter sensitivity, nested block validation, variogram, permutation importance |
| 16–17 | Interpretation, limitations, references |

Notebook comments and outputs are in Turkish.

## Limitations (summary)

The label is a satellite detection, not a confirmed ignition, and there is no field validation against forestry (OGM) records. Classes are balanced, so model scores are not calibrated probabilities. The model is not ready for operational decision support. See notebook Section 16 for details.

## License

MIT (see `LICENSE`).
