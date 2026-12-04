"""Ported from analysis script fig5_pub.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
S1=(pd.Timestamp('2026-04-10 00'),pd.Timestamp('2026-04-11 12')); S2=(pd.Timestamp('2026-04-11 12'),pd.Timestamp('2026-04-12 18'))
C1,C2='#f4d9a6','#f2a7a0'; BLUE='#1f5fa8'; RED='#c0392b'
def shade(ax): ax.axvspan(*S1,color=C1,alpha=.6,lw=0); ax.axvspan(*S2,color=C2,alpha=.6,lw=0)
fl=pd.read_csv(paths.RESULTS/'flux_hourly.csv',parse_dates=['time'],index_col='time'); rn=pd.read_csv(paths.RESULTS/'imerg_halfhourly.csv',parse_dates=['time'],index_col='time')
r3=rn.resample('3h').mean()
fig,ax=plt.subplots(3,1,figsize=(7.2,7.4),sharex=True)
# (a)
a=ax[0]; shade(a)
a.plot(fl.index,fl.ENT_100.rolling(6,center=True).mean(),'k',lw=1.7)
a.plot(fl.index,fl.SH_100.rolling(6,center=True).mean(),color='grey',lw=1.2)
a.set_ylim(0,640); a.set_ylabel('Upward flux (W m$^{-2}$)',fontweight='bold')
b=a.twinx(); b.plot(fl.index,fl.SST_100,color=BLUE,lw=1.4); b.set_ylim(26.2,31.0)
b.set_ylabel('ERA5 SST (°C)',color=BLUE,fontweight='bold'); b.tick_params(axis='y',colors=BLUE); b.spines['right'].set_visible(True); b.spines['right'].set_color(BLUE)
a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='LH + SH (r ≤ 100 km)'),Line2D([],[],color='grey',lw=1.2,label='SH only'),
                  Line2D([],[],color=BLUE,lw=1.4,label='ERA5 SST (right axis)')],loc='upper center',ncol=3,frameon=False,fontsize=8,bbox_to_anchor=(0.5,1.0))
a.set_title('(a) ERA5 surface enthalpy flux',loc='left',fontweight='bold',fontsize=9.5)
# (b)
a=ax[1]; shade(a)
a.plot(r3.index,r3.rain_r50,'k',lw=1.7); a.plot(r3.index,r3.rain_100_300,color='grey',lw=1.3)
a.set_ylim(0,32); a.set_ylabel('Rain rate (mm h$^{-1}$)',fontweight='bold')
a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='r ≤ 50 km'),Line2D([],[],color='grey',lw=1.3,label='100–300 km')],
         loc='upper left',ncol=2,frameon=False,fontsize=8)
a.set_title('(b) IMERG V07 Late: inner-core and outer rain',loc='left',fontweight='bold',fontsize=9.5)
# (c)
a=ax[2]; shade(a)
a.plot(r3.index,r3.asym1,'k',lw=1.7); a.set_ylim(0,2.1); a.set_ylabel('Asymmetry A$_1$ (0 = symmetric)',fontweight='bold')
b=a.twinx(); b.plot(r3.index,r3.sectors_ge5,color=RED,lw=1.3); b.set_ylim(0,1.4)
b.set_ylabel('Fraction of sectors\n≥ 5 mm h$^{-1}$ (20–100 km)',color=RED,fontweight='bold'); b.tick_params(axis='y',colors=RED); b.spines['right'].set_visible(True); b.spines['right'].set_color(RED)
b.set_yticks([0,.25,.5,.75,1.0])
a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='Wavenumber-1 asymmetry (r ≤ 150 km)'),Line2D([],[],color=RED,lw=1.3,label='Raining sectors (right axis)')],
         loc='upper center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(0.5,1.0))
a.set_title('(c) Rain symmetry',loc='left',fontweight='bold',fontsize=9.5)
a.set_xlim(pd.Timestamp('2026-04-09'),pd.Timestamp('2026-04-14')); a.xaxis.set_major_locator(mdates.DayLocator()); a.xaxis.set_major_formatter(mdates.DateFormatter('%d Apr'))
a.set_xlabel('Date (UTC, April 2026)',fontweight='bold')
for x in ax: x.grid(alpha=.25)
fig.legend(handles=[Patch(color=C1,alpha=.6,label='Stage 1: steady RI'),Patch(color=C2,alpha=.6,label='Stage 2: explosive RI')],
           loc='upper center',ncol=2,frameon=False,fontsize=8.5,bbox_to_anchor=(0.5,1.03))
fig.align_ylabels(ax); fig.tight_layout()
out=str(paths.FIGURES/'Figure6_flux_rain')
fig.savefig(out+'.png',dpi=1000); fig.savefig(out+'.pdf'); fig.savefig(out+'_preview.png',dpi=150)
print('saved')
