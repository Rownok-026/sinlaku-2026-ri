"""Ported from analysis script ocean_track.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
F=np.load(paths.RESULTS/paths.RESULTS/'ocean_fields.npz'); lat,lon=F['lat'],F['lon']; tt=pd.to_datetime(F['time'],unit='s')
LON,LAT=np.meshgrid(lon,lat)
O=File(paths.OSTIA); ost=O.read('analysed_sst')-273.15; ot=times_from(O,'time'); olat,olon=O.read('latitude'),O.read('longitude')
OLON,OLAT=np.meshgrid(olon,olat)
trk=track(); o=trk[trk.obs].loc[:'2026-04-14 00']
base=slice(0,7)   # 1-7 April mean = pre-storm baseline
B={k:np.nanmean(F[k][base],axis=0) for k in ['SST','D26','OHC','MLD','ILD','BLT']}
Bost=np.nanmean(ost[0:7],axis=0)
# check baseline stability: day-to-day OHC change at the loiter site before genesis
R=dist_km(8.2,151.1,LAT,LON)<=100
print('OHC at stage-1 loiter site (8.2N,151.1E, r<=100km), daily:')
print({str(d.date()):round(float(np.nanmean(F['OHC'][i][R])),1) for i,d in enumerate(tt)})
print('SST(OSTIA) same site:', {str(d.date())[5:]:round(float(np.nanmean(ost[i][dist_km(8.2,151.1,OLAT,OLON)<=100])),2) for i,d in enumerate(ot)})
print('MLD:', {str(d.date())[5:]:round(float(np.nanmean(F['MLD'][i][R])),0) for i,d in enumerate(tt)})
print('BLT:', {str(d.date())[5:]:round(float(np.nanmean(F['BLT'][i][R])),0) for i,d in enumerate(tt)})
rows=[]
for ti,x in o.iterrows():
    di=np.where(tt==ti.normalize())[0][0]; doi=np.where(ot==ti.normalize())[0][0]
    for rad in [100,200]:
        m=dist_km(x.lat,x.lon,LAT,LON)<=rad; mo=dist_km(x.lat,x.lon,OLAT,OLON)<=rad
        r=dict(time=ti,rad=rad,wind=x.wind,spd=x.spd,rmw=x.rmw)
        for k in ['SST','D26','OHC','MLD','BLT']:
            r[k+'_pre']=np.nanmean(B[k][m]); r[k+'_now']=np.nanmean(F[k][di][m])
        r['OSTIA_pre']=np.nanmean(Bost[mo]); r['OSTIA_now']=np.nanmean(ost[doi][mo])
        rows.append(r)
df=pd.DataFrame(rows); df.to_csv(paths.RESULTS/'ocean_along_track.csv',index=False)
d=df[df.rad==100].set_index('time')
for k in ['SST','D26','OHC','MLD','OSTIA']: d['d'+k]=d[k+'_now']-d[k+'_pre']
pd.set_option('display.width',250)
print(d[['wind','spd','rmw','OHC_pre','OHC_now','dOHC','D26_pre','D26_now','SST_pre','SST_now','OSTIA_pre','OSTIA_now','dOSTIA','MLD_pre','MLD_now','BLT_pre']].round(1).to_string())
# stage summaries
st={'pre-RI':('2026-04-09 00','2026-04-09 18'),'Stage1':('2026-04-10 00','2026-04-11 06'),'Stage2':('2026-04-11 12','2026-04-12 18')}
for rad in [100,200]:
    dd=df[df.rad==rad].set_index('time')
    print(f'\nr<={rad} km stage means:')
    print(pd.DataFrame({k:dd.loc[s:e].mean(numeric_only=True) for k,(s,e) in st.items()}).T[['OHC_pre','OHC_now','D26_pre','D26_now','SST_pre','SST_now','OSTIA_pre','OSTIA_now','MLD_pre','MLD_now','BLT_pre']].round(1).to_string())
# time storm spent within 100 km of loiter site
ft=trk.loc[:'2026-04-13']; inside=dist_km(8.2,151.1,ft.lat.values,ft.lon.values)<=100
print('\nhours within 100 km of 8.2N 151.1E:', inside.sum()*3, 'from', ft.index[inside][0], 'to', ft.index[inside][-1])
