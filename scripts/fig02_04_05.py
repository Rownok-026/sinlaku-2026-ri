"""Ported from analysis script figs_pub.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates, matplotlib.patches as mp
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
OUT=str(paths.FIGURES)+'/'
S1=(pd.Timestamp('2026-04-10 00'),pd.Timestamp('2026-04-11 12')); S2=(pd.Timestamp('2026-04-11 12'),pd.Timestamp('2026-04-12 18'))
C1,C2='#f4d9a6','#f2a7a0'; BLUE='#1f5fa8'; RED='#c0392b'; GOLD='#b8860b'; PUR='#7b3294'; GRN='#2a7a2a'; ORA='#d95f02'
def shade(ax): ax.axvspan(*S1,color=C1,alpha=.6,lw=0); ax.axvspan(*S2,color=C2,alpha=.6,lw=0)
def stage_legend(fig,y=1.03): fig.legend(handles=[Patch(color=C1,alpha=.6,label='Stage 1: steady RI'),Patch(color=C2,alpha=.6,label='Stage 2: explosive RI')],loc='upper center',ncol=2,frameon=False,fontsize=8.5,bbox_to_anchor=(0.5,y))
def tw(ax,col,label):
    b=ax.twinx(); b.spines['right'].set_visible(True); b.spines['right'].set_color(col); b.tick_params(axis='y',colors=col); b.set_ylabel(label,color=col,fontweight='bold'); return b
def ttl(ax,t): ax.set_title(t,loc='left',fontweight='bold',fontsize=9.5)
def datex(ax,lo='2026-04-09',hi='2026-04-15'):
    ax.set_xlim(pd.Timestamp(lo),pd.Timestamp(hi)); ax.xaxis.set_major_locator(mdates.DayLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter('%d Apr')); ax.set_xlabel('Date (UTC, April 2026)',fontweight='bold')
def save(fig,name):
    fig.savefig(OUT+name+'.png',dpi=1000); fig.savefig(OUT+name+'.pdf'); fig.savefig(OUT+name+'_preview.png',dpi=150); plt.close(fig)
trk=track(); o=trk[trk.obs]
which=sys.argv[1:] or ['2','3','4']
# ===== Fig 2 =====
if '2' in which:
    fig,ax=plt.subplots(4,1,figsize=(7.2,8.4),sharex=True)
    a=ax[0]; shade(a); a.plot(trk.index,trk.wind,'k-',lw=1.7); a.set_ylabel('Maximum wind (kt)',fontweight='bold'); a.set_ylim(0,200)
    b=tw(a,BLUE,'MSLP (hPa)'); b.plot(trk.index,trk.pres,color=BLUE,ls='--',lw=1.3); b.set_ylim(1015,860)
    a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='Maximum wind'),Line2D([],[],color=BLUE,ls='--',lw=1.3,label='MSLP (right axis, inverted)')],loc='upper left',ncol=2,frameon=False,fontsize=8)
    ttl(a,'(a) Intensity (JTWC, IBTrACS provisional)')
    a=ax[1]; shade(a); a.bar(o.index,o.dv24,width=0.2,color='#555'); a.axhline(30,color=RED,lw=1,ls=':'); a.set_ylim(-40,80)
    a.text(pd.Timestamp('2026-04-13 08'),33,'RI threshold (30 kt)',color=RED,fontsize=8,fontweight='bold')
    a.set_ylabel('24-h change (kt)',fontweight='bold'); ttl(a,'(b) 24-h intensity change from each 6-hourly time')
    a=ax[2]; shade(a); a.step(trk.index,trk.rmw,where='mid',color=GRN,lw=1.5); a.set_ylabel('Radius (nm)',fontweight='bold'); a.set_ylim(0,80)
    mw=pd.read_csv(paths.RESULTS/paths.RESULTS/'mw_eyewall.csv',parse_dates=['time']); mw=mw[mw.sensor!='ATMS']
    mk={'GMI':'o','AMSR2':'s','SSMIS':'^'}
    band=mw[(mw.time>='2026-04-10')&(mw.time<'2026-04-11')]; eye=mw[mw.time>='2026-04-11']
    for s_,m_ in mk.items():
        e=eye[eye.sensor==s_]; a.plot(e.time,e.r_eyewall_nm,m_,color=ORA,mec='k',mew=.6,ms=5.5,ls='none')
        b_=band[band.sensor==s_]; a.plot(b_.time,b_.r_eyewall_nm,m_,mfc='none',mec=ORA,mew=1.1,ms=5.5,ls='none')
    a.legend(handles=[Line2D([],[],color=GRN,lw=1.5,label='Operational RMW'),
                      Line2D([],[],marker='o',color=ORA,mec='k',ls='none',label='89-GHz eyewall ring'),
                      Line2D([],[],marker='o',mfc='none',mec=ORA,ls='none',label='Inner curved band (no eye)'),
                      Line2D([],[],marker='o',color='grey',ls='none',ms=4,label='GMI'),Line2D([],[],marker='s',color='grey',ls='none',ms=4,label='AMSR2'),Line2D([],[],marker='^',color='grey',ls='none',ms=4,label='SSMIS')],
             loc='upper right',ncol=2,frameon=False,fontsize=7.2)
    ttl(a,'(c) Inner-core size: operational RMW and passive-microwave ring radius')
    a=ax[3]; shade(a); a.plot(trk.index,trk.spd,color=PUR,lw=1.5); a.axhline(4,color=PUR,ls=':',lw=1); a.set_ylim(0,14); a.set_yticks(range(0,15,2))
    a.text(pd.Timestamp('2026-04-13 02'),4.4,'4 kt',color=PUR,fontsize=8,fontweight='bold'); a.set_ylabel('Translation (kt)',fontweight='bold'); ttl(a,'(d) Translation speed')
    for x in ax: x.grid(alpha=.25)
    datex(ax[3]); fig.align_ylabels(ax); fig.tight_layout(); stage_legend(fig,1.025); save(fig,'Figure2_timeline')
# ===== Fig 3 =====
if '3' in which:
    at=pd.read_csv(paths.RESULTS/'atm_hourly.csv',parse_dates=['time'],index_col='time')
    fig,ax=plt.subplots(3,1,figsize=(7.2,7.6),sharex=True)
    a=ax[0]; shade(a); a.plot(at.index,at.VWS_ann.rolling(6,center=True).mean(),'k',lw=1.7); a.plot(at.index,at.VWS_box_pt,color='grey',lw=1.1,ls='--')
    a.set_ylim(0,31); a.set_ylabel('200–850-hPa shear (m s$^{-1}$)',fontweight='bold')
    a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='200–800-km annulus (environment)'),Line2D([],[],color='grey',ls='--',lw=1.1,label='±3° storm-centred box, point-wise')],loc='upper center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(0.5,1.0))
    ttl(a,'(a) Vertical wind shear')
    a=ax[1]; shade(a); a.plot(at.index,at.RH500_ann,'k',lw=1.7); a.plot(at.index,at.RH500_in,color=BLUE,lw=1.2); a.plot(at.index,at.RH850_ann,color=GRN,lw=1.2)
    a.set_ylim(20,118); a.set_yticks(range(20,101,20)); a.set_ylabel('Relative humidity (%)',fontweight='bold')
    a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='500 hPa, 200–800 km'),Line2D([],[],color=BLUE,lw=1.2,label='500 hPa, r ≤ 200 km'),Line2D([],[],color=GRN,lw=1.2,label='850 hPa, 200–800 km')],loc='upper center',ncol=3,frameon=False,fontsize=8,bbox_to_anchor=(0.5,1.0))
    ttl(a,'(b) Relative humidity')
    a=ax[2]; shade(a); a.plot(at.index,at.VO850_in,'k',lw=1.7); a.set_ylim(0,58); a.set_ylabel('ζ$_{850}$ (10$^{-5}$ s$^{-1}$)',fontweight='bold')
    b=tw(a,ORA,'200-hPa divergence\n(10$^{-5}$ s$^{-1}$)'); b.plot(at.index,at.DIV200_r500.rolling(6,center=True).mean(),color=ORA,lw=1.3); b.set_ylim(0,5.2)
    a.legend(handles=[Line2D([],[],color='k',lw=1.7,label='850-hPa vorticity, r ≤ 200 km'),Line2D([],[],color=ORA,lw=1.3,label='200-hPa divergence, r ≤ 500 km (right axis)')],loc='upper center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(0.5,1.0))
    ttl(a,'(c) Low-level vorticity and upper-level divergence')
    for x in ax: x.grid(alpha=.25)
    datex(ax[2]); fig.align_ylabels(ax); fig.tight_layout(); stage_legend(fig,1.03); save(fig,'Figure4_atmosphere')
# ===== Fig 4 =====
if '4' in which:
    F=np.load(paths.RESULTS/'ocean_fields.npz'); lat,lon=F['lat'],F['lon']; tt=pd.to_datetime(F['time'],unit='s')
    base=np.nanmean(F['OHC'][0:7],0); land=np.isnan(F['SST'][0]); d12=F['OHC'][np.where(tt=='2026-04-12')[0][0]]-base
    seg=trk.loc['2026-04-09':'2026-04-15']
    fig=plt.figure(figsize=(8.6,8.4)); gs=fig.add_gridspec(2,2,height_ratios=[1.15,.85],hspace=.42,wspace=.42)
    for k,(fld,title,cm,vmin,vmax) in enumerate([(base,'(a) Pre-storm OHC (1–7 April mean)','YlOrRd',0,160),(d12,'(b) OHC change: 12 April minus pre-storm','RdBu_r',-80,80)]):
        a=fig.add_subplot(gs[0,k]); m=a.pcolormesh(lon,lat,np.ma.masked_where(land,fld),cmap=cm,vmin=vmin,vmax=vmax,shading='auto',rasterized=True)
        a.contourf(lon,lat,land.astype(float),levels=[.5,1.5],colors='#333')
        a.plot(seg.lon,seg.lat,'k-',lw=1); s1=seg.loc[S1[0]:S1[1]]; s2=seg.loc[S2[0]:S2[1]]
        a.plot(s1.lon,s1.lat,'-',color=GOLD,lw=3.2,solid_capstyle='round'); a.plot(s2.lon,s2.lat,'-',color=RED,lw=3.2,solid_capstyle='round')
        for ts in ['2026-04-09','2026-04-10','2026-04-11','2026-04-12','2026-04-13','2026-04-14']:
            p=trk.loc[ts+' 00:00']; a.plot(p.lon,p.lat,'ko',ms=3.2,zorder=5)
            lead={'2026-04-09':(153.8,9.6),'2026-04-10':(153.8,8.3),'2026-04-11':(153.8,7.0)}
            if ts in lead:
                a.annotate(ts[-2:]+' Apr',(p.lon,p.lat),xytext=lead[ts],fontsize=7,fontweight='bold',va='center',
                           bbox=dict(fc='white',ec='none',alpha=.8,pad=.6),arrowprops=dict(arrowstyle='-',lw=.6,color='k'))
            else:
                a.text(p.lon+.35,p.lat-.1,ts[-2:]+' Apr',fontsize=7,fontweight='bold',bbox=dict(fc='white',ec='none',alpha=.7,pad=.6))
        if k==1:
            a.add_patch(mp.Rectangle((149.8,7.0),3.4,3.6,fill=False,ec='red',lw=1.8)); a.text(149.85,6.35,'Cold wake',color='red',fontsize=8,fontweight='bold')
        a.set_xlim(143,156); a.set_ylim(5,17); a.set_aspect('equal')
        a.set_xticks(range(144,157,3)); a.set_xticklabels([f'{x}°E' for x in range(144,157,3)]); a.set_yticks(range(6,17,2)); a.set_yticklabels([f'{y}°N' for y in range(6,17,2)])
        ttl(a,title)
        cb=plt.colorbar(m,ax=a,orientation='horizontal',pad=.09,fraction=.05,aspect=30); cb.set_label('OHC (kJ cm$^{-2}$)' if k==0 else 'ΔOHC (kJ cm$^{-2}$)',fontweight='bold')
    fig.legend(handles=[Line2D([],[],color=GOLD,lw=3.2,label='Track, Stage 1 (steady RI)'),Line2D([],[],color=RED,lw=3.2,label='Track, Stage 2 (explosive RI)'),
                        Line2D([],[],color='k',lw=1,marker='o',ms=3.2,label='Track, 0000 UTC positions')],loc='upper center',ncol=3,frameon=False,fontsize=8.5,bbox_to_anchor=(0.5,0.965))
    ot=pd.read_csv(paths.RESULTS/'ocean_along_track.csv',parse_dates=['time']); ot=ot[ot.rad==100].set_index('time')
    a=fig.add_subplot(gs[1,0]); shade(a); a.plot(ot.index,ot.OHC_pre,'k--',lw=1.3); a.plot(ot.index,ot.OHC_now,'k-',lw=1.7)
    a.set_ylim(20,135); a.set_ylabel('OHC, r ≤ 100 km (kJ cm$^{-2}$)',fontweight='bold')
    b=tw(a,BLUE,'OSTIA SST change (°C)'); b.plot(ot.index,ot.OSTIA_now-ot.OSTIA_pre,color=BLUE,lw=1.3); b.set_ylim(-2.6,0.4); b.set_yticks([-2.5,-2,-1.5,-1,-.5,0])
    a.legend(handles=[Line2D([],[],color='k',ls='--',lw=1.3,label='OHC pre-storm'),Line2D([],[],color='k',lw=1.7,label='OHC in-storm'),Line2D([],[],color=BLUE,lw=1.3,label='ΔSST (right)')],loc='lower left',ncol=1,frameon=True,framealpha=.85,edgecolor='none',fontsize=7.5,handlelength=1.8)
    ttl(a,'(c) Ocean under the storm'); a.set_xlim(pd.Timestamp('2026-04-09'),pd.Timestamp('2026-04-14 06')); a.xaxis.set_major_locator(mdates.DayLocator()); a.xaxis.set_major_formatter(mdates.DateFormatter('%d')); a.set_xlabel('Date (April 2026)',fontweight='bold'); a.grid(alpha=.25)
    a=fig.add_subplot(gs[1,1]); R=dist_km(8.2,151.1,*np.meshgrid(lat,lon,indexing='ij'))<=100
    a.axvspan(pd.Timestamp('2026-04-09 12'),pd.Timestamp('2026-04-11 12'),color='grey',alpha=.22,lw=0)
    a.plot(tt,[np.nanmean(F['OHC'][i][R]) for i in range(len(tt))],'k-o',ms=3,lw=1.6); a.set_ylim(0,140); a.set_ylabel('OHC (kJ cm$^{-2}$)',fontweight='bold')
    b=tw(a,BLUE,'GLORYS SST (°C)'); b.plot(tt,[np.nanmean(F['SST'][i][R]) for i in range(len(tt))],color=BLUE,lw=1.4); b.set_ylim(26.0,30.3)
    a.legend(handles=[Line2D([],[],color='k',marker='o',ms=3,lw=1.6,label='OHC'),Line2D([],[],color=BLUE,lw=1.4,label='SST (right)'),Patch(color='grey',alpha=.22,label='Storm within 100 km (51 h)')],loc='lower left',ncol=1,frameon=True,framealpha=.85,edgecolor='none',fontsize=7.5,handlelength=1.8)
    ttl(a,'(d) Stage-1 site (8.2°N, 151.1°E)'); a.xaxis.set_major_locator(mdates.DayLocator(interval=4)); a.xaxis.set_major_formatter(mdates.DateFormatter('%d')); a.set_xlabel('Date (April 2026)',fontweight='bold'); a.grid(alpha=.25)
    stage_legend(fig,0.455)
    save(fig,'Figure5_ocean')
print('done',which)
