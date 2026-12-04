"""Ported from analysis script clim2.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
f=File(paths.IBTRACS)
w=f.read('usa_wind'); t=f.read('time'); spd=f.read('storm_speed'); season=f.read('season'); lat=f.read('lat'); lon=f.read('lon')
name=[b''.join(r).decode().strip() for r in f.read('name')]
win=[]; per=[]
for i in range(w.shape[0]):
    if not (1991<=season[i]<=2026): continue
    ok=~np.isnan(t[i])&~np.isnan(w[i]); ti=t[i][ok]; wi=w[i][ok]; si=spd[i][ok]; la=lat[i][ok]
    hrs=np.round((ti%1)*24).astype(int); m=np.isin(hrs,[0,6,12,18]); ti,wi,si,la=ti[m],wi[m],si[m],la[m]
    if len(ti)<5: continue
    month=(pd.Timestamp('1858-11-17')+pd.Timedelta(days=float(ti[0]))).month
    best=-999
    for j in range(len(ti)):
        k=np.where(np.isclose(ti,ti[j]+1.0,rtol=0,atol=0.01))[0]
        if not len(k): continue
        k=k[0]; dv=wi[k]-wi[j]; best=max(best,dv)
        if dv>=30:
            win.append(dict(season=int(season[i]),name=name[i],dv24=dv,spd_mean=np.nanmean(si[j:k+1]),lat=la[j],month=month,w0=wi[j]))
    per.append(dict(season=int(season[i]),name=name[i],month=month,dv24max=best,vmax=np.nanmax(wi)))
W_=pd.DataFrame(win); S_=pd.DataFrame(per)
hist=W_[W_.season<=2025]
print('RI 24-h windows 1991-2025:',len(hist))
for thr in [3,4,5]:
    print(f'  fraction with mean translation speed <= {thr} kt:', round(100*(hist.spd_mean<=thr).mean(),1),'%')
ex=hist[hist.dv24>=60]
print('Explosive windows (>=60kt/24h):',len(ex),' mean speed median',ex.spd_mean.median().round(1),'| <=5kt:',round(100*(ex.spd_mean<=5).mean(),1),'%')
print('RI windows median speed', hist.spd_mean.median().round(1), 'IQR', hist.spd_mean.quantile([.25,.75]).round(1).tolist())
sin=W_[W_.season==2026]; print('\nSinlaku RI windows:'); print(sin[['dv24','spd_mean','lat','w0']].round(1).to_string())
# storms with a >=36h stretch of RI while slow (<=4 kt mean)
# percentile of Sinlaku peak among Jan-Apr storms
h=S_[(S_.season<=2025)&(S_.vmax>=34)]
print('\nJan-Apr storms 1991-2025:',(h.month<=4).sum(),'; with peak >=154 kt:', ((h.month<=4)&(h.vmax>=154)).sum(), h[(h.month<=4)&(h.vmax>=150)][['season','name','vmax']].values.tolist())
print('Jan-Apr with dv24max>=64:', h[(h.month<=4)&(h.dv24max>=64)][['season','name','dv24max','vmax']].values.tolist())
print('All-season pctile of 64 kt:', round(100*(h.dv24max<64).mean(),1), '| storms >=64:', (h.dv24max>=64).sum())
# Surigae 2021 track summary
i=[k for k in range(len(name)) if name[k]=='SURIGAE' and season[k]==2021][0]
ok=~np.isnan(t[i]); tt=pd.Timestamp('1858-11-17')+pd.to_timedelta(t[i][ok],unit='D')
sg=pd.DataFrame({'wind':w[i][ok],'spd':spd[i][ok],'lat':lat[i][ok],'lon':lon[i][ok],'rmw':f.read('usa_rmw')[i][ok]},index=tt.round('h'))
sg=sg[sg.index.hour%6==0]; sg['dv24']=sg.wind.shift(-4)-sg.wind
print('\nSurigae 2021 around RI:'); print(sg[(sg.wind>=40)&(sg.index<=sg.wind.idxmax()+pd.Timedelta('12h'))].round(1).to_string())
W_.to_csv(paths.RESULTS/'ri_windows.csv',index=False); S_.to_csv(paths.RESULTS/'storm_summary.csv',index=False)
