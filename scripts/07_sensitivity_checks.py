"""Ported from analysis script checks.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
E=File(paths.ERA5_PL); lat=E.read('latitude'); lon=E.read('longitude'); T=times_from(E,'valid_time')
LON,LAT=np.meshgrid(lon,lat); W=np.cos(np.radians(LAT)); lev=E.read('pressure_level'); order=np.argsort(-lev); assert np.allclose(lev[order],[850,500,200]), lev
u=E.read('u')[:,order]; v=E.read('v')[:,order]   # 0=850, 2=200 hPa
trk=track(); pos=interp_track(trk,T)
def m(f,mask): return np.nansum(f*W*mask)/np.nansum(W*mask)
rows=[]
for it,ti in enumerate(T):
    R=dist_km(pos.loc[ti,'lat'],pos.loc[ti,'lon'],LAT,LON); r={'time':ti}
    for a,b in [(200,800),(200,600),(300,900),(400,1000)]:
        mk=(R>=a)&(R<=b); r[f'{a}-{b}']=np.hypot(m(u[it][2],mk)-m(u[it][0],mk),m(v[it][2],mk)-m(v[it][0],mk))
    rows.append(r)
s=pd.DataFrame(rows).set_index('time'); s.to_csv(paths.RESULTS/'shear_radius_sensitivity.csv')
st={'pre':('2026-04-09 00','2026-04-09 23'),'S1':('2026-04-10 00','2026-04-11 11'),'S2':('2026-04-11 12','2026-04-12 18'),'post':('2026-04-12 19','2026-04-14 23')}
print('Shear sensitivity (stage means, m/s):'); print(pd.DataFrame({k:s.loc[a:b].mean() for k,(a,b) in st.items()}).round(1).to_string())
sm=s.rolling(6,center=True).mean()
for c in s.columns: print(c,'first <3 m/s on 11 Apr:', sm[c].loc['2026-04-10 12':][sm[c].loc['2026-04-10 12':]<3].index[:1].tolist())
# IMERG radius of max azimuthal-mean rain
P=File(paths.IMERG); pl,po=P.read('lat'),P.read('lon'); tp=times_from(P,'time'); pr=P.read('precipitation')
PLON,PLAT=np.meshgrid(po,pl); pp=interp_track(trk,tp+pd.Timedelta('15min'))
bins=np.arange(0,160,10); out=[]
for k,ti in enumerate(tp):
    R=dist_km(pp.iloc[k].lat,pp.iloc[k].lon,PLAT,PLON); prof=[np.nanmean(pr[k][(R>=a)&(R<a+10)]) for a in bins]
    out.append((ti,bins[int(np.nanargmax(prof))]+5))
rm=pd.Series(dict(out)).resample('6h').median(); rm.rename('imerg_rmax_km').to_csv(paths.RESULTS/'imerg_rain_radius.csv')
print('\nIMERG radius of max azimuthal-mean rain (km, 6-h median):'); print(rm.to_string())
print('best-track RMW (km):', (trk.rmw*1.852).resample('6h').first().loc[:'2026-04-13 18'].round(0).to_dict().values())
