"""Figure 3: 89-GHz inner-core sequence (needs results/mw_grids.pkl from 06_microwave_eyewall.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku import paths
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9})
g = pd.read_pickle(paths.RESULTS / "mw_grids.pkl")
sel = [("20260410_0012_GPM_GMI","GMI 89 GHz",False),("20260410_0917_F16_SSMIS","SSMIS F16 91 GHz",False),
       ("20260411_0317_GCOMW1_AMSR2","AMSR2 89 GHz",True),("20260411_1534_GCOMW1_AMSR2","AMSR2 89 GHz",True),
       ("20260412_0849_F16_SSMIS","SSMIS F16 91 GHz",True),("20260412_1207_GPM_GMI","GMI 89 GHz",True),
       ("20260412_2341_GPM_GMI","GMI 89 GHz",True),("20260413_0307_GCOMW1_AMSR2","AMSR2 89 GHz",True)]
def stage(t):
    if t < pd.Timestamp("2026-04-11 12"): return "steady RI"
    if t < pd.Timestamp("2026-04-12 18"): return "explosive RI"
    return "post-peak"
ax0 = np.arange(-300, 303, 3.0)
fig, axs = plt.subplots(2, 4, figsize=(7.2, 4.35), sharex=True, sharey=True)
th = np.linspace(0, 2*np.pi, 200)
for i,(a,(k,lab,ring)) in enumerate(zip(axs.flat, sel)):
    v = g[k]; t = pd.to_datetime(k[:13], format="%Y%m%d_%H%M")
    m = a.pcolormesh(ax0, ax0, v["G"], cmap="turbo_r", vmin=180, vmax=290, shading="auto", rasterized=True)
    a.plot(0, 0, "+", color="k", ms=8, mew=1.6)
    if ring:
        a.plot(v["cx"]+v["r"]*np.cos(th), v["cy"]+v["r"]*np.sin(th), color="w", ls="--", lw=1.1)
        txt = ("partial " if k.startswith("20260411_0317") else "") + f"ring {v['r']:.0f} km ({v['r']/1.852:.0f} nm)"
    else:
        txt = "curved band, no eye"
    a.set_xlim(-150, 150); a.set_ylim(-150, 150); a.set_aspect("equal")
    a.set_xticks([-100,0,100]); a.set_yticks([-100,0,100])
    a.set_title(f"({chr(97+i)}) {t:%d Apr %H%M} UTC\n{lab}", fontsize=8, fontweight="bold", loc="left")
    a.text(0.03, 0.04, txt, transform=a.transAxes, fontsize=7, fontweight="bold", color="k",
           bbox=dict(fc="w", ec="none", alpha=.85, pad=1.5))
    a.text(0.97, 0.96, stage(t), transform=a.transAxes, ha="right", va="top", fontsize=6.8,
           bbox=dict(fc="w", ec="none", alpha=.85, pad=1.5))
for a in axs[1]: a.set_xlabel("x (km)", fontweight="bold")
for a in axs[:,0]: a.set_ylabel("y (km)", fontweight="bold")
fig.subplots_adjust(left=.08, right=.98, top=.93, bottom=.2, wspace=.08, hspace=.32)
cax = fig.add_axes([.25, .065, .5, .025])
cb = fig.colorbar(m, cax=cax, orientation="horizontal", extend="both")
cb.set_label("89–91-GHz polarization-corrected brightness temperature (K)", fontweight="bold")
out = str(paths.FIGURES / "Figure3_microwave")
fig.savefig(out+".png", dpi=1000); fig.savefig(out+".pdf"); fig.savefig(out+"_preview.png", dpi=150)
