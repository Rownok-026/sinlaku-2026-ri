"""Download every input dataset into data/ with the file names that sinlaku/paths.py expects.

Usage (local machine or Google Colab):
    pip install -r requirements-download.txt
    python scripts/00_download_data.py                 # everything
    python scripts/00_download_data.py ibtracs map     # only some groups

Groups and the free accounts they need
    ibtracs  IBTrACS v04r01 WP netCDF (NOAA NCEI)                         - none
    map      ETOPO1 (NOAA ERDDAP, stride 10) + Natural Earth 50m land     - none
    era5     ERA5 pressure levels + single levels (Copernicus CDS)        - CDS account; ~/.cdsapirc with your key,
                                                                             and accept the ERA5 licences on the CDS website
    ocean    GLORYS12V1 + OSTIA (Copernicus Marine)                       - Copernicus Marine account (prompted once)
    imerg    GPM IMERG V07 half-hourly (NASA GES DISC)                    - Earthdata login; authorise "NASA GESDISC DATA ARCHIVE"
    gpm1c    GPM 1C V08A GMI/AMSR2/SSMIS/ATMS swaths, subset to the storm  - Earthdata login (same as imerg)

Notes
* IMERG: the paper used the Late run (GPM_3IMERGHHL) because the Final run was not yet available.
  Set IMERG_PRODUCT below to "GPM_3IMERGHH" to use the Final run once it exists (results may differ slightly).
* IBTrACS is updated continuously. The Sinlaku track used in the paper is frozen in
  data/snapshot/sinlaku_track_ibtracs_snapshot.csv; the downloaded file is used for the 1991-2025 climatology.
* Total download after subsetting: about 0.4 GB.
"""
import os, sys, glob, shutil, zipfile, pathlib, urllib.request
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku import paths

# analysis domains
OCEAN = dict(lon=(140.0, 160.0), lat=(5.0, 20.0))        # ocean, fluxes, rain, microwave
ATMOS = dict(lon=(140.0, 165.0), lat=(5.0, 35.0))        # ERA5 pressure levels (800-km annulus), OSTIA map
IMERG_PRODUCT = "GPM_3IMERGHHL"                           # Late run, as used in the paper


def _mk(p):
    p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); return p


def _get(url, dst):
    dst = _mk(dst)
    if dst.exists():
        print("exists:", dst); return
    print("GET", url); urllib.request.urlretrieve(url, dst); print(" ->", dst)


# --------------------------------------------------------------------------- IBTrACS / maps
def ibtracs():
    _get("https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/"
         "v04r01/access/netcdf/IBTrACS.WP.v04r01.nc", paths.IBTRACS)


def map_data():
    _get("https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo360.nc?"
         "altitude%5B(-70.0):10:(80.0)%5D%5B(0.0):10:(359.9)%5D", paths.ETOPO)
    _get("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson", paths.NE_LAND)


# --------------------------------------------------------------------------- ERA5
def _cds_unpack(tmp, targets):
    """CDS may return a zip with one file per stepType; rename members onto `targets` {key-in-name: path}."""
    if zipfile.is_zipfile(tmp):
        with zipfile.ZipFile(tmp) as z:
            for m in z.namelist():
                for key, dst in targets.items():
                    if key in m:
                        with z.open(m) as src, open(_mk(dst), "wb") as out:
                            shutil.copyfileobj(src, out)
                        print(" ->", dst)
        os.remove(tmp)
    else:
        shutil.move(tmp, _mk(list(targets.values())[0])); print(" ->", list(targets.values())[0])


def era5():
    import cdsapi
    c = cdsapi.Client()
    hours = [f"{h:02d}:00" for h in range(24)]
    if not paths.ERA5_PL.exists():
        tmp = str(paths.ERA5_PL) + ".download"
        c.retrieve("reanalysis-era5-pressure-levels", {
            "product_type": ["reanalysis"],
            "variable": ["u_component_of_wind", "v_component_of_wind", "relative_humidity",
                         "vorticity", "divergence", "geopotential"],
            "pressure_level": ["850", "500", "200"],
            "year": ["2026"], "month": ["04"], "day": [f"{d:02d}" for d in range(9, 15)], "time": hours,
            "area": [ATMOS["lat"][1], ATMOS["lon"][0], ATMOS["lat"][0], ATMOS["lon"][1]],
            "data_format": "netcdf", "download_format": "unarchived"}, _mk(tmp))
        _cds_unpack(tmp, {".nc": paths.ERA5_PL})
    if not (paths.ERA5_SFC_ACCUM.exists() and paths.ERA5_SFC_INST.exists()):
        tmp = str(paths.ERA5_SFC_ACCUM) + ".download"
        c.retrieve("reanalysis-era5-single-levels", {
            "product_type": ["reanalysis"],
            "variable": ["surface_latent_heat_flux", "surface_sensible_heat_flux", "mean_sea_level_pressure",
                         "10m_u_component_of_wind", "10m_v_component_of_wind", "sea_surface_temperature"],
            "year": ["2026"], "month": ["04"], "day": [f"{d:02d}" for d in range(7, 16)], "time": hours,
            "area": [OCEAN["lat"][1], OCEAN["lon"][0], OCEAN["lat"][0], OCEAN["lon"][1]],
            "data_format": "netcdf", "download_format": "unarchived"}, _mk(tmp))
        _cds_unpack(tmp, {"accum": paths.ERA5_SFC_ACCUM, "instant": paths.ERA5_SFC_INST})


# --------------------------------------------------------------------------- Copernicus Marine
def ocean():
    import copernicusmarine
    copernicusmarine.login()   # prompts once, stores credentials
    if not paths.GLORYS.exists():
        for ds_id in ["cmems_mod_glo_phy_my_0.083deg_P1D-m", "cmems_mod_glo_phy_myint_0.083deg_P1D-m"]:
            try:
                copernicusmarine.subset(
                    dataset_id=ds_id, variables=["thetao", "so", "mlotst"],
                    minimum_longitude=OCEAN["lon"][0], maximum_longitude=OCEAN["lon"][1],
                    minimum_latitude=OCEAN["lat"][0], maximum_latitude=OCEAN["lat"][1],
                    minimum_depth=0, maximum_depth=460,
                    start_datetime="2026-04-01T00:00:00", end_datetime="2026-04-17T00:00:00",
                    output_directory=str(paths.GLORYS.parent), output_filename=paths.GLORYS.name)
                print("GLORYS from", ds_id); break
            except Exception as e:     # the "my" product lags real time; "myint" is the interim extension
                print("GLORYS failed with", ds_id, "->", e)
    for dst, box, start, end in [(paths.OSTIA, OCEAN, "2026-04-01", "2026-04-17"),
                                 (paths.OSTIA_MAP, ATMOS, "2026-04-09", "2026-04-14")]:
        if dst.exists():
            continue
        copernicusmarine.subset(
            dataset_id="METOFFICE-GLO-SST-L4-NRT-OBS-SST-V2", variables=["analysed_sst"],
            minimum_longitude=box["lon"][0], maximum_longitude=box["lon"][1],
            minimum_latitude=box["lat"][0], maximum_latitude=box["lat"][1],
            start_datetime=start + "T00:00:00", end_datetime=end + "T00:00:00",
            output_directory=str(dst.parent), output_filename=dst.name)


# --------------------------------------------------------------------------- NASA GES DISC
def imerg():
    import earthaccess, h5py, netCDF4
    if paths.IMERG.exists():
        print("exists:", paths.IMERG); return
    earthaccess.login()
    res = earthaccess.search_data(short_name=IMERG_PRODUCT, version="07",
                                  temporal=("2026-04-09T00:00:00", "2026-04-13T23:59:59"),
                                  bounding_box=(OCEAN["lon"][0], OCEAN["lat"][0], OCEAN["lon"][1], OCEAN["lat"][1]))
    raw = _mk(paths.DATA / "imerg" / "raw" / "x").parent
    files = sorted(earthaccess.download(res, str(raw)))
    pcp, times = [], []
    for fn in files:
        with h5py.File(fn, "r") as h:
            lon = h["Grid/lon"][:]; lat = h["Grid/lat"][:]
            i0, i1 = np.searchsorted(lon, OCEAN["lon"][0]), np.searchsorted(lon, OCEAN["lon"][1])
            j0, j1 = np.searchsorted(lat, OCEAN["lat"][0]), np.searchsorted(lat, OCEAN["lat"][1])
            p = h["Grid/precipitation"][0, i0:i1, j0:j1].astype("float32"); p[p < 0] = np.nan
            pcp.append(p.T); times.append(int(h["Grid/time"][0]))          # seconds since 1980-01-06
    with netCDF4.Dataset(_mk(paths.IMERG), "w") as d:
        d.createDimension("time", len(times)); d.createDimension("lat", j1 - j0); d.createDimension("lon", i1 - i0)
        v = d.createVariable("time", "f8", ("time",)); v.units = "seconds since 1980-01-06 00:00:00"; v[:] = times
        d.createVariable("lat", "f4", ("lat",))[:] = lat[j0:j1]
        d.createVariable("lon", "f4", ("lon",))[:] = lon[i0:i1]
        v = d.createVariable("precipitation", "f4", ("time", "lat", "lon"), zlib=True, fill_value=np.nan)
        v.units = "mm/hr"; v.source = IMERG_PRODUCT + " V07"; v[:] = np.stack(pcp)
    shutil.rmtree(raw)
    print(" ->", paths.IMERG)


def gpm1c():
    """GPM 1C V08A intercalibrated brightness temperatures, every pass over 8-26N 135-158E, 9 Apr 18Z - 13 Apr 06Z.
    Each granule is cut to the box and saved as a small .npz (keys <swath>_lat/_lon/_Tc/_time/_Tcinfo/_hdr)."""
    import earthaccess, h5py
    earthaccess.login()
    products = ["GPM_1CGPMGMI", "GPM_1CGCOMW1AMSR2", "GPM_1CF16SSMIS", "GPM_1CF17SSMIS", "GPM_1CF18SSMIS",
                "GPM_1CNPPATMS", "GPM_1CNOAA20ATMS", "GPM_1CNOAA21ATMS"]
    box = (135, 8, 158, 26)
    out = paths.GPM1C_DIR; out.mkdir(parents=True, exist_ok=True)
    raw = out / "raw"; raw.mkdir(exist_ok=True)
    for sn in products:
        g = earthaccess.search_data(short_name=sn, temporal=("2026-04-09T18:00:00", "2026-04-13T06:00:00"), bounding_box=box)
        print(f"{sn:22s} {len(g):3d} granules")
        for f in earthaccess.download(g, str(raw)):
            res = {}
            with h5py.File(f, "r") as h:
                for grp in h.keys():
                    G = h[grp]
                    if not isinstance(G, h5py.Group) or "Latitude" not in G:
                        continue
                    lat, lon = G["Latitude"][:], G["Longitude"][:]
                    m = (lat >= box[1]) & (lat <= box[3]) & (lon >= box[0]) & (lon <= box[2])
                    rows = np.where(m.any(1))[0]
                    if rows.size == 0:
                        continue
                    r0, r1 = rows.min(), rows.max() + 1
                    res[f"{grp}_lat"] = lat[r0:r1]; res[f"{grp}_lon"] = lon[r0:r1]; res[f"{grp}_Tc"] = G["Tc"][r0:r1]
                    st = G["ScanTime"]
                    res[f"{grp}_time"] = np.stack([st[k][r0:r1] for k in
                                                   ["Year", "Month", "DayOfMonth", "Hour", "Minute", "Second"]], 1)
                    res[f"{grp}_Tcinfo"] = np.bytes_(str({k: str(v) for k, v in G["Tc"].attrs.items()}))
                    res[f"{grp}_hdr"] = np.bytes_(str({k: str(v) for k, v in G.attrs.items()}))
            if res:
                np.savez_compressed(out / (os.path.basename(f).rsplit(".", 1)[0] + ".npz"), **res)
            os.remove(f)
    shutil.rmtree(raw, ignore_errors=True)


GROUPS = {"ibtracs": ibtracs, "map": map_data, "era5": era5, "ocean": ocean, "imerg": imerg, "gpm1c": gpm1c}

if __name__ == "__main__":
    want = sys.argv[1:] or list(GROUPS)
    for k in want:
        print(f"\n===== {k} =====")
        GROUPS[k]()
    print("\nDone. Inputs are in", paths.DATA)
