# Two-stage rapid intensification of Super Typhoon Sinlaku (2026) over a self-cooled ocean

Code and derived data for the paper

> Sarder, S. R., A. Moontahab, N. U. Nahar, T. S. Khan, and T. Akter (2026). *Two-stage rapid intensification of Super Typhoon Sinlaku (2026) over a self-cooled ocean:
> roles of vertical wind shear, inner-core contraction and translation speed.* Submitted to *Tropical Cyclone Research and Review*.

Every number, table and figure in the paper can be regenerated from public data with the scripts here.

![Figure 2](figures/Figure2_timeline_preview.png)

## What the analysis shows

Sinlaku intensified from 39 to 154 kt in 66 h (10–12 April 2026) in two stages:

* **Steady stage** (10 Apr 00Z – 11 Apr 12Z): +30–35 kt per 24 h while moving at 3.2 kt. The storm cooled its own
  ocean: OHC within 100 km fell 31% below the pre-storm value, and by 72% at the site where it stalled for 51 h.
* **Explosive stage** (11 Apr 12Z – 12 Apr 18Z): +64 kt in 24 h. It began as the 200–800-km environmental shear halved
  (≈5 → 2 m s⁻¹) and as the eyewall closed and contracted (89-GHz ring 38 → 22–26 km), over even cooler water
  (OHC −38%) and with a lower ERA5 surface enthalpy flux.

## Quick start

```bash
git clone https://github.com/Rownok-026/sinlaku-2026-ri.git
cd sinlaku-2026-ri
pip install -r requirements-download.txt     # analysis-only: requirements.txt
python scripts/00_download_data.py           # needs free CDS, Copernicus Marine and Earthdata accounts (see data/README.md)
python scripts/run_all.py                    # ~2 min analysis + figures; writes results/ and figures/
```

Inputs can live anywhere: `export SINLAKU_DATA=/path/to/data` (likewise `SINLAKU_RESULTS`, `SINLAKU_FIGURES`).

## Repository layout

```
sinlaku/            shared code: paths.py (all file names), common.py (track, distances, D26/OHC), ncio.py (netCDF reader)
scripts/            numbered analysis steps, figure scripts, downloader, run_all.py
data/               inputs (not committed except snapshot/); see data/README.md
results/            derived time series and tables (CSV, committed)
figures/            regenerated figures (1000-dpi PNG + PDF; previews committed)
```

## From script to paper

| Script | Output (results/) | Used for |
|---|---|---|
| `01_atmosphere.py` | `atm_hourly.csv` – storm-relative shear (200–800-km annulus and ±3° box), RH, vorticity, divergence | Sect. 4.2, Fig. 4, Table 2 |
| `02_ocean_fields.py` | `ocean_fields.npz` – daily D26, OHC, isothermal-layer depth, MLD, barrier layer (GLORYS12V1) | Sect. 4.3, Fig. 5 |
| `03_ocean_along_track.py` | `ocean_along_track.csv` – pre-storm vs same-day OHC/D26/SST within 100 and 200 km | Sect. 4.3, Fig. 5, Table 2 |
| `04_flux_rain.py` | `flux_hourly.csv`, `imerg_halfhourly.csv` – ERA5 LH+SH; IMERG rain, wavenumber-1 asymmetry, sector coverage | Sect. 4.3–4.4, Fig. 6, Table 2 |
| `05_climatology.py` | `ri_windows.csv`, `storm_summary.csv` – all WNP 24-h RI windows 1991–2025 and their translation speeds | Sect. 4.4, Fig. 7 |
| `06_microwave_eyewall.py` | `mw_eyewall.csv`, `mw_grids.pkl` – 89/91-GHz PCT eyewall-ring radius per pass | Sects. 3.6, 4.1, Figs. 2c and 3 |
| `07_sensitivity_checks.py` | `shear_radius_sensitivity.csv`, `imerg_rain_radius.csv` | Sect. 4.2 robustness |
| `08_table2.py` | `table2_stage_means.csv` | Table 2 |

| Figure | Script |
|---|---|
| 1 Study area and track | `fig01_study_area.py` |
| 2 Intensity, 24-h change, inner-core size, translation | `fig02_04_05.py 2` |
| 3 89-GHz inner-core sequence | `fig03_microwave.py` |
| 4 Storm-relative atmosphere | `fig02_04_05.py 3` |
| 5 Upper-ocean response | `fig02_04_05.py 4` |
| 6 Surface flux and rain structure | `fig06_flux_rain.py` |
| 7 Climatology and Surigae (2021) | `fig07_climatology.py` |
| 8 Schematic | `fig08_schematic.py` |

## Methods in brief

* **RI stages.** RI = ≥30 kt in 24 h (Kaplan and DeMaria 2003) from every synoptic time; the RI period is split at the
  start of the largest 24-h gain (11 Apr 12Z). Intensity changes use 6-hourly synoptic records only.
* **Environment.** Cosine-latitude-weighted means over the 200–800-km annulus (SHIPS radii); shear is the magnitude of
  the difference of annulus-mean 200- and 850-hPa winds. The ±3° box is computed only to show its contamination by
  the storm's own circulation. Sensitivity to 200–600, 300–900 and 400–1000 km annuli is in script 07.
* **Ocean.** D26 by linear interpolation; OHC = ρ cₚ ∫₀^D26 (T − 26) dz with ρ = 1026 kg m⁻³, cₚ = 3985 J kg⁻¹ K⁻¹
  (Leipper and Volgenau 1972), trapezoidal rule; points warm to the seabed (reefs) are masked. Barrier layer =
  isothermal-layer depth (T₁₀ₘ − 0.2 °C) − GLORYS MLD. Pre-storm = 1–7 April mean; in-storm = same-day field.
* **Fluxes.** ERA5 hourly accumulations / 3600 s, sign-reversed (upward positive); ERA5 under-resolves the core, so only
  trends are interpreted.
* **Rain.** A₁ = 2|⟨P e^{iθ}⟩| / ⟨P⟩ within 150 km; fraction of eight 45° sectors (20–100 km) with mean ≥ 5 mm h⁻¹.
* **Microwave.** PCT = 1.818 T_V − 0.818 T_H (Spencer et al. 1989) from GPM 1C V08A (Berg et al. 2016), regridded to a
  3-km storm-centred grid; centre refined within 60 km by maximising eye-to-ring contrast; ring radius = radius of the
  coldest azimuthal-mean PCT (≥ 9 km). ATMS (≈30-km footprint) is excluded. The ring radius is an upper bound on the
  RMW. Passes on 9–10 April show curved bands without an eye (classified by inspection; Fig. 3a, b).

## Reproducibility notes

* **Track.** IBTrACS is updated continuously and the JTWC record for 2026 is provisional. The record used in the paper
  is frozen in `data/snapshot/`; set `SINLAKU_TRACK=ibtracs` to rerun with the current file.
* **IMERG** is the V07 Late run (the Final run was not available at the time of analysis).
* **GLORYS12V1** comes from the `my` product or, for recent dates, its interim (`myint`) extension.
* **Verification.** Running this repository on the original input files reproduces the CSVs used in the paper exactly
  and all eight figures pixel-for-pixel.
* **netCDF reader.** `sinlaku/ncio.py` uses `netCDF4`. It applies `_FillValue`/`missing_value` and
  `scale_factor`/`add_offset` only (not `valid_min/max`), matching the original analysis. A ctypes HDF5 fallback is
  included for environments where `netCDF4` cannot be installed.

## Data sources and licences

IBTrACS (NOAA NCEI); ERA5 (Copernicus Climate Change Service, Hersbach et al. 2020); GLORYS12V1 and OSTIA (Copernicus
Marine Service); IMERG V07 and GPM 1C V08A (NASA GES DISC); ETOPO1 (Amante and Eakins 2009); Natural Earth. These data
are not redistributed here; see each provider's licence. Code: MIT licence. Derived CSVs in `results/`: CC BY 4.0.

## Citation

Archived release: [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24837278.svg)](https://doi.org/10.5281/zenodo.24837278)

Please cite the paper and the archived release (GitHub's "Cite this repository" button uses `CITATION.cff`).

## Contact

Ashraful Moontahab (corresponding author), Bangladesh Institute of Maritime Research and Development (BIMRAD), Dhaka,
Bangladesh. E-mail: ashrafulmoontahab163@gmail.com · ORCID [0009-0006-5318-8723](https://orcid.org/0009-0006-5318-8723)

Shamin Rownok Sarder, Department of Oceanography and Hydrography, Bangladesh Maritime University, Dhaka, Bangladesh.
ORCID [0009-0004-9402-5723](https://orcid.org/0009-0004-9402-5723)
