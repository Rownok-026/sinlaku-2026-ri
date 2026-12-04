"""Ported from analysis script flux_rain.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
trk=track()
# ---------- ERA5 surface fluxes ----------
A=File(paths.ERA5_SFC_ACCUM); I=File(paths.ERA5_SFC_INST)
lat,lon=A.read('latitude'),A.read('longitude'); te=times_from(A,'valid_time'); LON,LAT=np.meshgrid(lon,lat); W=np.cos(np.radians(LAT))
LH=-A.read('slhf')/3600; SH=-A.read('sshf')/3600   # upward positive, W m-2
sst=I.read('sst')-273.15; ws=np.hypot(I.read('u10'),I.read('v10')); msl=I.read('msl')/100
sel=(te>=trk.index[0])&(te<=pd.Timestamp('2026-04-14 23:00')); tsel=te[sel]; pos=interp_track(trk,tsel)
rows=[]
for k,ti in zip(np.where(sel)[0],tsel):
    R=dist_km(pos.loc[ti,'lat'],pos.loc[ti,'lon'],LAT,LON)
    r=dict(time=ti)
    for rad in [100,200]:
        m=R<=rad; f=lambda x: np.nansum(x[k]*W*m)/np.nansum(W*m)
        r[f'LH_{rad}']=f(LH); r[f'SH_{rad}']=f(SH); r[f'SST_{rad}']=f(sst); r[f'WS_{rad}']=f(ws)
    r['WSmax']=np.nanmax(ws[k][R<=300]); r['MSLmin']=np.nanmin(msl[k][R<=300])
    rows.append(r)
fl=pd.DataFrame(rows).set_index('time'); fl['ENT_100']=fl.LH_100+fl.SH_100; fl['ENT_200']=fl.LH_200+fl.SH_200
fl.to_csv(paths.RESULTS/'flux_hourly.csv')
st={'pre-RI':('2026-04-09 00','2026-04-09 23'),'Stage1':('2026-04-10 00','2026-04-11 11'),'Stage2':('2026-04-11 12','2026-04-12 18'),'post':('2026-04-12 19','2026-04-14 23')}
pd.set_option('display.width',250)
print('ERA5 fluxes (W m-2, upward +), stage means:')
print(pd.DataFrame({k:fl.loc[s:e].mean() for k,(s,e) in st.items()}).T.round(1).to_string())
print('ERA5 min MSLP', fl.MSLmin.min().round(1), 'at', fl.MSLmin.idxmin(), '| max 10m wind', fl.WSmax.max().round(1),'m/s (best track peak 154 kt = 79 m/s)')
# ---------- IMERG rain structure ----------
P=File(paths.IMERG); pl,po=P.read('lat'),P.read('lon'); tp=times_from(P,'time'); pr=P.read('precipitation')
PLON,PLAT=np.meshgrid(po,pl)
ppos=interp_track(trk,tp+pd.Timedelta('15min'))   # mid-point of half-hour
rows=[]
for k,ti in enumerate(tp):
    la,lo=ppos.iloc[k].lat,ppos.iloc[k].lon
    R=dist_km(la,lo,PLAT,PLON)
    dx=(PLON-lo)*np.cos(np.radians(la)); dy=PLAT-la; az=np.arctan2(dy,dx)
    p=pr[k]
    r=dict(time=ti)
    m100=R<=100; r['rain_r100']=np.nanmean(p[m100]); r['rain_r50']=np.nanmean(p[R<=50]); r['rain_100_300']=np.nanmean(p[(R>100)&(R<=300)])
    r['conv_frac_r100']=np.nanmean(p[m100]>=10)   # fraction of r<=100 km with >=10 mm/h
    # azimuthal wavenumber-1 symmetry in 0-150 km ring band
    ring=(R<=150)&~np.isnan(p)
    a0=np.nanmean(p[ring]); c=np.nanmean(p[ring]*np.cos(az[ring])); s=np.nanmean(p[ring]*np.sin(az[ring]))
    r['asym1']=2*np.hypot(c,s)/a0 if a0>0 else np.nan   # 0 = symmetric
    # quadrant coverage: fraction of 8 sectors in 20-100 km with mean>=5 mm/h
    band=(R>=20)&(R<=100)&~np.isnan(p); sec=((az[band]+np.pi)//(np.pi/4)).astype(int)
    r['sectors_ge5']=np.mean([np.mean(p[band][sec==i])>=5 if np.any(sec==i) else False for i in range(8)])
    rows.append(r)
rn=pd.DataFrame(rows).set_index('time'); rn.to_csv(paths.RESULTS/'imerg_halfhourly.csv')
print('\nIMERG (Late) stage means:')
print(pd.DataFrame({k:rn.loc[s:e].mean() for k,(s,e) in st.items()}).T.round(2).to_string())
r6=rn.resample('6h',label='left').mean()
print('\n6-hourly IMERG:'); print(r6.round(2).to_string())
