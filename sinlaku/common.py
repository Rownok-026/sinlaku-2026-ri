"""Shared helpers: best track, time decoding, distances, D26/OHC."""
import numpy as np
import pandas as pd
from .ncio import File
from . import paths

R_EARTH = 6371.0
_trapz = getattr(np, "trapezoid", None) or np.trapz
IBTRACS_EPOCH = pd.Timestamp("1858-11-17")


def _rowmean(a):
    """Mean of the four R34 quadrants, NaN where no quadrant is reported."""
    a = np.where(a > 0, a, np.nan)
    n = np.sum(~np.isnan(a), axis=1)
    return np.where(n > 0, np.nansum(a, axis=1) / np.maximum(n, 1), np.nan)


def storm_index(f=None, name=paths.STORM_NAME, season=paths.STORM_SEASON):
    f = f or File(paths.IBTRACS)
    names = [b"".join(r).decode().strip() for r in f.read("name")]
    seasons = f.read("season")
    idx = [i for i, (n, s) in enumerate(zip(names, seasons)) if n == name and s == season]
    if len(idx) != 1:
        raise ValueError(f"found {len(idx)} records for {name} {season}")
    return idx[0]


def _track_from_ibtracs():
    f = File(paths.IBTRACS)
    i = storm_index(f)
    w = f.read("usa_wind")[i]
    ok = ~np.isnan(w)
    t = IBTRACS_EPOCH + pd.to_timedelta(f.read("time")[i][ok], unit="D")
    r34 = f.read("usa_r34")[i][ok]
    return pd.DataFrame({
        "time": pd.DatetimeIndex(t).round("min"),
        "lat": np.round(f.read("lat")[i][ok], 2), "lon": np.round(f.read("lon")[i][ok], 2),   # float32 in file; best track is 0.1 deg
        "usa_wind": w[ok], "usa_pres": f.read("usa_pres")[i][ok], "usa_rmw": f.read("usa_rmw")[i][ok],
        "usa_r34_ne": r34[:, 0], "usa_r34_se": r34[:, 1], "usa_r34_sw": r34[:, 2], "usa_r34_nw": r34[:, 3],
        "usa_roci": f.read("usa_roci")[i][ok], "storm_speed": f.read("storm_speed")[i][ok],
        "storm_dir": f.read("storm_dir")[i][ok],
        "iflag": [b"".join(r).decode() for r in f.read("iflag")[i][ok]],
    })


def track(source=None):
    """Sinlaku best track (JTWC/USA fields, IBTrACS v04r01), indexed by time.

    source = "snapshot" (default): data/snapshot/sinlaku_track_ibtracs_snapshot.csv, the provisional
             record used in the paper (frozen so results reproduce exactly);
             "ibtracs": read the current IBTrACS file (e.g. after the final JTWC best track is released).
    Set the default with the SINLAKU_TRACK environment variable.
    obs = original 6-hourly synoptic record (IFLAG starts with 'O'); others are 3-hourly interpolations.
    dv24 = 24-h change in maximum wind starting at each time.
    """
    import os
    source = source or os.environ.get("SINLAKU_TRACK", "snapshot")
    if source == "snapshot" and paths.TRACK_SNAPSHOT.exists():
        raw = pd.read_csv(paths.TRACK_SNAPSHOT, parse_dates=["time"])
    else:
        raw = _track_from_ibtracs()
    r34 = raw[["usa_r34_ne", "usa_r34_se", "usa_r34_sw", "usa_r34_nw"]].to_numpy(float)
    df = pd.DataFrame({
        "lat": raw.lat.values, "lon": raw.lon.values, "wind": raw.usa_wind.values, "pres": raw.usa_pres.values,
        "rmw": raw.usa_rmw.values, "r34": _rowmean(r34), "roci": raw.usa_roci.values, "spd": raw.storm_speed.values,
        "STORM_DIR": raw.storm_dir.values, "obs": raw.iflag.str[0].eq("O").values,
    }, index=pd.DatetimeIndex(raw.time, name="t"))
    df["dv24"] = df.wind.shift(-8) - df.wind        # 8 x 3 h = 24 h ahead
    return df


def times_from(f, name, units_override=None):
    v = f.read(name)
    u = units_override or f.vars[name]["attrs"].get("units", "")
    if isinstance(u, bytes):
        u = u.decode()
    unit, _, origin = u.partition(" since ")
    mult = {"seconds": "s", "minutes": "m", "hours": "h", "days": "D"}[unit.strip()]
    return pd.to_datetime(origin.strip()) + pd.to_timedelta(v, unit=mult)


def dist_km(lat0, lon0, LAT, LON):
    p1, p2 = np.radians(lat0), np.radians(LAT)
    dl = np.radians(LON - lon0)
    c = np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl)
    return R_EARTH * np.arccos(np.clip(c, -1, 1))


def interp_track(trk, when):
    """Linear interpolation of storm centre to arbitrary times."""
    s = trk[["lat", "lon"]].astype(float)
    idx = s.index.union(pd.DatetimeIndex(when))
    s = s.reindex(idx).interpolate(method="time")
    return s.loc[pd.DatetimeIndex(when)]


def d26_ohc(prof, z):
    """D26 (m) and OHC (kJ cm-2) from one temperature profile (Leipper & Volgenau 1972)."""
    ok = ~np.isnan(prof)
    p, zz = prof[ok], z[ok]
    if len(p) < 2 or p[0] < 26:
        return np.nan, 0.0
    k = np.where(p < 26)[0]
    if len(k) == 0:
        return np.nan, np.nan          # warm to the bottom of available data (reef/atoll)
    k = k[0]
    d = zz[k - 1] + (p[k - 1] - 26) / (p[k - 1] - p[k]) * (zz[k] - zz[k - 1])
    zi = np.concatenate([[0.0], zz[:k], [d]])
    ti = np.concatenate([[p[0]], p[:k], [26.0]])
    return d, 1026 * 3985 * _trapz(ti - 26, zi) / 1e7


# stage definitions used throughout the paper (UTC)
STAGES = {
    "pre-RI": ("2026-04-09 00:00", "2026-04-09 23:59"),
    "steady": ("2026-04-10 00:00", "2026-04-11 11:59"),
    "explosive": ("2026-04-11 12:00", "2026-04-12 18:00"),
    "post-peak": ("2026-04-12 18:01", "2026-04-14 23:59"),
}
