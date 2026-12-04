"""Passive-microwave eyewall size for Sinlaku (2026) from GPM 1C V08A swaths.

For each overpass: pick the ~89 GHz channel (PCT89 for GMI/AMSR2, 91H for SSMIS, 88.2QV for ATMS),
regrid to a 3-km storm-centred grid, refine the centre (search +-60 km around the interpolated best track
for the point that maximises eye-to-ring contrast), then take the azimuthal-mean profile.
Eyewall radius = radius of the coldest azimuthal-mean Tb within 0-200 km; also report eye contrast
and ring closure (fraction of azimuth colder than eye-minus-15 K at that radius).
"""
import sys, glob, os, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku import paths
import numpy as np, pandas as pd
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
from sinlaku.common import track, interp_track

SRC = str(paths.GPM1C_DIR) + "/"
OUT = str(paths.RESULTS) + "/"
trk = track()

# sensor -> (group, channel indices, label, approx 89-GHz footprint km)
def pick(sensor, d):
    if sensor == "GMI":     # S1: 89V=idx7, 89H=idx8
        T = d["S1_Tc"]; v, h = T[..., 7], T[..., 8]; g = "S1"; lab = "PCT89"; fp = 6
        val = 1.818 * v - 0.818 * h
    elif sensor == "AMSR2":  # S5 = 89 A-scan (V,H)
        T = d["S5_Tc"]; v, h = T[..., 0], T[..., 1]; g = "S5"; lab = "PCT89"; fp = 4
        val = 1.818 * v - 0.818 * h
    elif sensor == "SSMIS":  # S4 = 91.665 V,H
        T = d["S4_Tc"]; v, h = T[..., 0], T[..., 1]; g = "S4"; lab = "PCT91"; fp = 14
        val = 1.818 * v - 0.818 * h
    elif sensor == "ATMS":   # S3 = 88.2 QV
        T = d["S3_Tc"]; g = "S3"; lab = "88QV"; fp = 32
        val = T[..., 0]
    bad = (val < 50) | (val > 330)
    val = np.where(bad, np.nan, val)
    return g, val, lab, fp


def scan_times(t6):
    t6 = t6.astype(int)
    return pd.to_datetime(dict(year=t6[:, 0], month=t6[:, 1], day=t6[:, 2],
                               hour=t6[:, 3], minute=t6[:, 4], second=t6[:, 5]), errors="coerce")


def to_xy(lat, lon, lat0, lon0):
    x = (lon - lon0) * 111.2 * np.cos(np.radians(lat0))
    y = (lat - lat0) * 111.2
    return x, y


rows = []
grids = {}
step = 3.0
ax = np.arange(-300, 300 + step, step)
GX, GY = np.meshgrid(ax, ax)
R = np.hypot(GX, GY)
for f in sorted(glob.glob(SRC + "*.npz")):
    name = os.path.basename(f)
    sensor = name.split(".")[2]
    plat = name.split(".")[1]
    d = np.load(f)
    g, val, lab, fp = pick(sensor, d)
    lat, lon = d[g + "_lat"], d[g + "_lon"]
    st = scan_times(d[g + "_time"])
    # iterate overpass time
    tmid = st[len(st) // 2]
    for _ in range(3):
        c = interp_track(trk, [tmid]).iloc[0]
        dd = np.hypot(*to_xy(lat, lon, c.lat, c.lon))
        i, j = np.unravel_index(np.nanargmin(dd), dd.shape)
        tmid = st[i]
    if pd.isna(tmid) or tmid < trk.index[0] or tmid > trk.index[-1]:
        continue
    c = interp_track(trk, [tmid]).iloc[0]
    x, y = to_xy(lat, lon, c.lat, c.lon)
    dmin = np.nanmin(np.hypot(x, y))
    if dmin > 15:          # centre not inside the swath
        continue
    sel = (np.abs(x) < 330) & (np.abs(y) < 330) & np.isfinite(val)
    if sel.sum() < 50:
        continue
    G = griddata((x[sel], y[sel]), val[sel], (GX, GY), method="linear")
    # how much of the inner 150 km is covered
    cov = np.isfinite(G[R < 150]).mean()
    Gs = np.where(np.isfinite(G), G, np.nanmean(G))
    Gs = gaussian_filter(Gs, max(fp / step / 2, 0.7))
    Gs[~np.isfinite(G)] = np.nan

    # centre refinement: maximise eye-minus-ring contrast
    best = (-np.inf, 0, 0)
    rb = np.arange(0, 201, step)
    for cx in np.arange(-60, 61, step):
        for cy in np.arange(-60, 61, step):
            rr = np.hypot(GX - cx, GY - cy)
            k = np.digitize(rr.ravel(), rb) - 1
            ok = (k >= 0) & (k < len(rb) - 1) & np.isfinite(Gs.ravel())
            prof = np.bincount(k[ok], Gs.ravel()[ok], len(rb) - 1) / np.maximum(np.bincount(k[ok], None, len(rb) - 1), 1)
            n = np.bincount(k[ok], None, len(rb) - 1)
            prof[n < 1] = np.nan
            if np.isnan(prof[:3]).any():
                continue
            eye = np.nanmean(Gs[rr < 9])
            jmin = np.nanargmin(prof[3:67]) + 3     # ring between 9 and 200 km
            score = eye - prof[jmin]
            if score > best[0]:
                best = (score, cx, cy)
    sc, cx, cy = best
    rr = np.hypot(GX - cx, GY - cy)
    k = np.digitize(rr.ravel(), rb) - 1
    ok = (k >= 0) & (k < len(rb) - 1) & np.isfinite(Gs.ravel())
    n = np.bincount(k[ok], None, len(rb) - 1)
    prof = np.bincount(k[ok], Gs.ravel()[ok], len(rb) - 1) / np.maximum(n, 1)
    prof[n < 1] = np.nan
    rmid = rb[:-1] + step / 2
    jmin = np.nanargmin(prof[3:67]) + 3
    r_ew = rmid[jmin]
    # ring closure at r_ew: fraction of azimuth (36 sectors) with Tb < eye-15 K
    th = np.degrees(np.arctan2(GY - cy, GX - cx)) % 360
    ring = (np.abs(rr - r_ew) <= max(step * 1.5, fp / 2)) & np.isfinite(Gs)
    eye = np.nanmean(Gs[rr < 9])
    sect = []
    for s in range(36):
        m = ring & (th >= s * 10) & (th < s * 10 + 10)
        sect.append(np.nanmin(Gs[m]) if m.any() else np.nan)
    sect = np.array(sect)
    closure = np.nanmean(sect < eye - 15) if np.isfinite(sect).any() else np.nan
    sec_cov = np.isfinite(sect).mean()
    key = f"{tmid:%Y%m%d_%H%M}_{plat}_{sensor}"
    grids[key] = dict(G=Gs, cx=cx, cy=cy, r=r_ew, lab=lab)
    rows.append(dict(time=tmid, platform=plat, sensor=sensor, chan=lab, fp_km=fp,
                     trk_lat=c.lat, trk_lon=c.lon, dx=cx, dy=cy, offset_km=np.hypot(cx, cy),
                     coverage150=cov, eye_Tb=eye, ring_Tb=prof[jmin], contrast=sc,
                     r_eyewall_km=r_ew, r_eyewall_nm=r_ew / 1.852, closure=closure, sector_cov=sec_cov,
                     prof=";".join(f"{p:.1f}" for p in prof[:50])))
df = pd.DataFrame(rows).sort_values("time").reset_index(drop=True)
df.to_csv(OUT + "mw_eyewall.csv", index=False)
pd.to_pickle(grids, OUT + "mw_grids.pkl")
pd.set_option("display.width", 220)
print(df.drop(columns=["prof", "trk_lat", "trk_lon", "dx", "dy"]).round(2).to_string())
