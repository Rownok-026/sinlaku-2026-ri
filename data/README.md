# Input data

Nothing in this folder is committed except `snapshot/`. Populate it with

```bash
pip install -r requirements-download.txt
python scripts/00_download_data.py          # or: ... ibtracs map era5 ocean imerg gpm1c
```

or point `SINLAKU_DATA` at a folder laid out like this:

| Path | Dataset | Variables, domain, period | Source / account |
|---|---|---|---|
| `ibtracs/IBTrACS.WP.v04r01.nc` | IBTrACS v04r01, western North Pacific | all fields; 1991–2026 used | NOAA NCEI, no account |
| `era5/era5_pl_9-14apr2026.nc` | ERA5 pressure levels | u, v, r, vo, d, z at 850/500/200 hPa; 5–35°N, 140–165°E; hourly 9–14 Apr 2026 | Copernicus CDS |
| `era5/era5_sfc_7-15apr2026_accum.nc` | ERA5 single levels (accumulated) | slhf, sshf; 5–20°N, 140–160°E; hourly 7–15 Apr | Copernicus CDS |
| `era5/era5_sfc_7-15apr2026_instant.nc` | ERA5 single levels (instantaneous) | msl, sst, u10, v10; same | Copernicus CDS |
| `ocean/glorys_1-17apr2026.nc` | GLORYS12V1 (GLOBAL_MULTIYEAR_PHY_001_030) | thetao, so (0–454 m), mlotst; 5–20°N, 140–160°E; daily 1–17 Apr | Copernicus Marine |
| `ocean/ostia_1-17apr2026.nc` | OSTIA L4 NRT (SST_GLO_SST_L4_NRT_OBSERVATIONS_010_001) | analysed_sst; 5–20°N, 140–160°E; daily 1–17 Apr | Copernicus Marine |
| `ocean/ostia_9-14apr2026_map.nc` | OSTIA L4 NRT | analysed_sst; 5–35°N, 140–165°E; 9–14 Apr (land mask for Fig. 1b) | Copernicus Marine |
| `imerg/imerg_9-13apr2026.nc` | GPM IMERG V07 **Late** run, half-hourly | precipitation; 5–20°N, 140–160°E; 9–13 Apr | NASA GES DISC (Earthdata) |
| `gpm1c/*.npz` | GPM 1C V08A (GMI, AMSR2, SSMIS F16–18, ATMS) | intercalibrated Tb per swath, cut to 8–26°N, 135–158°E; passes 9 Apr 18Z – 13 Apr 06Z | NASA GES DISC (Earthdata) |
| `map/etopo360_coarse.nc` | ETOPO1 ice surface, every 10th point | altitude, 70°S–80°N | NOAA ERDDAP, no account |
| `map/ne_50m_land.geojson` | Natural Earth 1:50m land | polygons | naturalearthdata.com, no account |

`snapshot/sinlaku_track_ibtracs_snapshot.csv` (committed) is the provisional JTWC record of Sinlaku from
IBTrACS v04r01 as downloaded for the paper (November 2026). The analysis uses it by default so that the
numbers reproduce exactly; set `SINLAKU_TRACK=ibtracs` to use the track in the current IBTrACS file instead
(for example after the final JTWC best track is released).
