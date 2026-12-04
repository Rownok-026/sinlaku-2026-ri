"""Central place for every input and output path.

Inputs live under DATA (default: <repo>/data; override with the SINLAKU_DATA environment variable).
Run scripts/00_download_data.py (or follow data/README.md) to populate it.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("SINLAKU_DATA", ROOT / "data"))
RESULTS = Path(os.environ.get("SINLAKU_RESULTS", ROOT / "results"))
FIGURES = Path(os.environ.get("SINLAKU_FIGURES", ROOT / "figures"))
RESULTS.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

# ---- input files (names produced by scripts/00_download_data.py) ----
IBTRACS = DATA / "ibtracs" / "IBTrACS.WP.v04r01.nc"
ERA5_PL = DATA / "era5" / "era5_pl_9-14apr2026.nc"                 # u, v, r, vo, d, z at 850/500/200 hPa, hourly
ERA5_SFC_ACCUM = DATA / "era5" / "era5_sfc_7-15apr2026_accum.nc"    # slhf, sshf
ERA5_SFC_INST = DATA / "era5" / "era5_sfc_7-15apr2026_instant.nc"   # msl, sst, u10, v10
GLORYS = DATA / "ocean" / "glorys_1-17apr2026.nc"                    # thetao, so, mlotst
OSTIA = DATA / "ocean" / "ostia_1-17apr2026.nc"                      # analysed_sst, 140-160E 5-20N
OSTIA_MAP = DATA / "ocean" / "ostia_9-14apr2026_map.nc"               # analysed_sst, 140-165E 5-35N (land mask for Fig. 1b)
IMERG = DATA / "imerg" / "imerg_9-13apr2026.nc"                      # precipitation (Late run V07)
GPM1C_DIR = DATA / "gpm1c"                                           # *.npz swath subsets (GMI/AMSR2/SSMIS/ATMS)
NE_LAND = DATA / "map" / "ne_50m_land.geojson"
ETOPO = DATA / "map" / "etopo360_coarse.nc"

TRACK_SNAPSHOT = ROOT / "data" / "snapshot" / "sinlaku_track_ibtracs_snapshot.csv"   # committed

# ---- storm identity ----
STORM_NAME = "SINLAKU"
STORM_SEASON = 2026
