"""Ported from analysis script fig6_pub.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
trk=track()
W_=pd.read_csv(paths.RESULTS/'ri_windows.csv'); h=W_[W_.season<=2025]; sin=W_[W_.season==2026]
frac4=100*(h.spd_mean<=4).mean()
fig,ax=plt.subplots(1,2,figsize=(9,3.7))
# ---- (a) ----
a=ax[0]
a.hist(h.spd_mean.clip(upper=30),bins=np.arange(0,31,1),color='#c8c8c8',edgecolor='w',zorder=1)
ytop=270
for n,(_,r) in enumerate(sin.iterrows()):
    a.vlines(r.spd_mean,0,215,color='#b8860b' if n<6 else '#c0392b',lw=1.4,zorder=2)
a.vlines(4,0,252,color='k',linestyles=':',lw=1.2,zorder=3)
a.annotate(f'{frac4:.1f}% of RI windows moved at ≤ 4 kt',xy=(4,250),xytext=(5.6,250),
           fontsize=8.5,fontweight='bold',va='center',ha='left',
           arrowprops=dict(arrowstyle='-|>',color='k',lw=1.0,shrinkA=1,shrinkB=0))
ymax=ytop
handles=[Line2D([],[],color='#b8860b',lw=1.6,label='Sinlaku, steady stage'),
         Line2D([],[],color='#c0392b',lw=1.6,label='Sinlaku, explosive stage'),
         Line2D([],[],color='k',ls=':',lw=1.2,label='4-kt threshold')]
a.legend(handles=handles,loc='upper right',bbox_to_anchor=(1.0,0.80),frameon=False,fontsize=8)
a.set_xlim(0,30); a.set_ylim(0,ymax)
a.set_xlabel('Mean translation speed over 24-h RI window (kt)',fontweight='bold'); a.set_ylabel('Number of RI windows',fontweight='bold')
a.set_title(f'(a) WNP RI windows, 1991–2025 (n = {len(h)})',loc='left',fontweight='bold',fontsize=9.5)
# ---- (b) ----
f=File(paths.IBTRACS); nm=[b''.join(r).decode().strip() for r in f.read('name')]; se=f.read('season')
i=[k for k in range(len(nm)) if nm[k]=='SURIGAE' and se[k]==2021][0]
tt=pd.Timestamp('1858-11-17')+pd.to_timedelta(f.read('time')[i],unit='D')
sg=pd.DataFrame({'wind':f.read('usa_wind')[i],'spd':f.read('storm_speed')[i]},index=tt.round('h')).dropna()
a=ax[1]; t0s=pd.Timestamp('2026-04-11 12'); t0g=pd.Timestamp('2021-04-16 06')
x1=(trk.index-t0s)/pd.Timedelta('1h'); x2=(sg.index-t0g)/pd.Timedelta('1h')
a.plot(x1,trk.wind,color='#c0392b',lw=1.8); a.plot(x2,sg.wind,color='#1f5fa8',lw=1.8)
b=a.twinx(); b.plot(x1,trk.spd,color='#c0392b',ls=':',lw=1.3); b.plot(x2,sg.spd,color='#1f5fa8',ls=':',lw=1.3)
b.set_ylabel('Translation speed (kt)',fontweight='bold'); b.spines['right'].set_visible(True); b.set_ylim(0,30)
a.set_xlim(-72,60); a.axvline(0,color='k',lw=.8); a.grid(alpha=.25)
a.set_xlabel('Hours from start of largest 24-h intensity gain',fontweight='bold'); a.set_ylabel('Maximum wind (kt)',fontweight='bold')
h2=[Line2D([],[],color='#c0392b',lw=1.8,label='Sinlaku (2026)'),Line2D([],[],color='#1f5fa8',lw=1.8,label='Surigae (2021)'),
    Line2D([],[],color='grey',lw=1.8,label='Max wind (left axis)'),Line2D([],[],color='grey',ls=':',lw=1.3,label='Translation speed (right axis)')]
a.legend(handles=h2,loc='upper left',frameon=False,fontsize=7.8)
a.set_title('(b) April analogue: Surigae (2021)',loc='left',fontweight='bold',fontsize=9.5)
fig.tight_layout()
out=str(paths.FIGURES/'Figure7_climatology')
fig.savefig(out+'.png',dpi=1000); fig.savefig(out+'.pdf'); fig.savefig(out+'_preview.png',dpi=150)
print('saved')
