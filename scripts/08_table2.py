"""Table 2: stage-mean storm, atmospheric, oceanic and rainfall characteristics.

Reads the CSVs written by scripts 01, 03, 04 and 06 and writes results/table2_stage_means.csv.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *
from sinlaku import paths

R = paths.RESULTS
trk = track()
atm = pd.read_csv(R / "atm_hourly.csv", parse_dates=["time"], index_col="time")
flx = pd.read_csv(R / "flux_hourly.csv", parse_dates=["time"], index_col="time")
rain = pd.read_csv(R / "imerg_halfhourly.csv", parse_dates=["time"], index_col="time")
oce = pd.read_csv(R / "ocean_along_track.csv", parse_dates=["time"])
oce = oce[oce.rad == 100].set_index("time")
mw = pd.read_csv(R / "mw_eyewall.csv", parse_dates=["time"])
mw = mw[mw.sensor != "ATMS"].set_index("time")

# hourly stage windows (atmosphere, fluxes, rain, track)
ST = {"Pre-RI": ("2026-04-09 00", "2026-04-09 23"), "Steady RI": ("2026-04-10 00", "2026-04-11 11"),
      "Explosive RI": ("2026-04-11 12", "2026-04-12 18"), "Post-peak": ("2026-04-12 19", "2026-04-14 23")}
# ocean values use 6-hourly synoptic positions (daily GLORYS/OSTIA fields)
STO = {"Pre-RI": ("2026-04-09 00", "2026-04-09 18"), "Steady RI": ("2026-04-10 00", "2026-04-11 06"),
       "Explosive RI": ("2026-04-11 12", "2026-04-12 18"), "Post-peak": ("2026-04-13 00", "2026-04-14 00")}


# stage start/end used for the maximum-wind row (value at the start and at the end of each stage)
SE = {"Pre-RI": ("2026-04-09 00", "2026-04-09 23"), "Steady RI": ("2026-04-10 00", "2026-04-11 12"),
      "Explosive RI": ("2026-04-11 12", "2026-04-12 18"), "Post-peak": ("2026-04-12 18", "2026-04-14 23")}


def rng(x):
    return f"{x.min():.0f}–{x.max():.0f}"


def r1(x, nd=1):
    """Round half up (as in the manuscript), not banker's rounding."""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


rows = {}
for k, (a, b) in ST.items():
    oa, ob = STO[k]
    o = oce.loc[oa:ob]
    w = trk.loc[a:b]                     # 3-hourly track
    ws = trk.loc[SE[k][0]:SE[k][1]].wind
    m = mw.loc[a:b]
    rows[k] = {
        "Maximum wind (kt), start–end": f"{ws.iloc[0]:.0f}–{ws.iloc[-1]:.0f}",
        "Mean translation speed (kt)": r1(w.spd.mean()),
        "RMW (nm)": rng(w.rmw),
        "Shear, 200–800 km (m s-1)": round(atm.loc[a:b].VWS_ann.mean(), 1),
        "Shear, ±3° box (m s-1)": round(atm.loc[a:b].VWS_box_pt.mean(), 1),
        "500-hPa RH, 200–800 km (%)": round(atm.loc[a:b].RH500_ann.mean()),
        "500-hPa RH, ≤200 km (%)": round(atm.loc[a:b].RH500_in.mean()),
        "850-hPa vorticity, ≤200 km (1e-5 s-1)": round(atm.loc[a:b].VO850_in.mean()),
        "200-hPa divergence, ≤500 km (1e-5 s-1)": round(atm.loc[a:b].DIV200_r500.mean(), 1),
        "OHC ≤100 km, pre-storm / in-storm (kJ cm-2)": f"{o.OHC_pre.mean():.0f} / {o.OHC_now.mean():.0f}",
        "OHC change (%)": round(100 * (o.OHC_now.mean() / o.OHC_pre.mean() - 1)),
        "OSTIA SST change (°C)": round((o.OSTIA_now - o.OSTIA_pre).mean(), 1),
        "ERA5 LH + SH, ≤100 km (W m-2)": round(flx.loc[a:b].ENT_100.mean()),
        "IMERG rain, ≤50 km (mm h-1)": round(rain.loc[a:b].rain_r50.mean(), 1),
        "Rain asymmetry A1": round(rain.loc[a:b].asym1.mean(), 2),
        "89-GHz ring radius (km), passes": ", ".join(f"{r:.0f}" for r in m.r_eyewall_km) or "none",
    }
tab = pd.DataFrame(rows)
tab.to_csv(R / "table2_stage_means.csv")
pd.set_option("display.width", 200)
print(tab.to_string())
