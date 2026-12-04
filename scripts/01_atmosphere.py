"""Ported from analysis script atm.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
E=File(paths.ERA5_PL); lat=E.read('latitude'); lon=E.read('longitude'); T=times_from(E,'valid_time')
LON,LAT=np.meshgrid(lon,lat); W=np.cos(np.radians(LAT))
lev=E.read('pressure_level'); order=np.argsort(-lev); assert np.allclose(lev[order],[850,500,200]), lev
V={k:E.read(k)[:,order] for k in ['u','v','r','vo','d']}   # level index 0=850, 1=500, 2=200 hPa
trk=track(); pos=interp_track(trk,T)
def m(f,mask): return np.nansum(f*W*mask)/np.nansum(W*mask)
rows=[]
for it,ti in enumerate(T):
    la,lo=pos.loc[ti,'lat'],pos.loc[ti,'lon']; R=dist_km(la,lo,LAT,LON)
    inner=R<=200; ann=(R>=200)&(R<=800); box=(abs(LAT-la)<=3)&(abs(LON-lo)<=3); r500=R<=500
    u,v=V['u'][it],V['v'][it]
    du=m(u[2],ann)-m(u[0],ann); dv=m(v[2],ann)-m(v[0],ann)
    du5=m(u[2],r500)-m(u[0],r500); dv5=m(v[2],r500)-m(v[0],r500)
    rows.append(dict(time=ti,lat=la,lon=lo,
      VWS_ann=np.hypot(du,dv), VWS_ann_dir=(np.degrees(np.arctan2(du,dv))+360)%360,  # direction shear vector points TOWARD
      VWS_r500=np.hypot(du5,dv5), VWS_box_pt=m(np.hypot(u[2]-u[0],v[2]-v[0]),box),
      RH500_ann=m(V['r'][it][1],ann), RH500_in=m(V['r'][it][1],inner), RH500_box=m(V['r'][it][1],box),
      RH850_ann=m(V['r'][it][0],ann), RH850_in=m(V['r'][it][0],inner),
      VO850_in=m(V['vo'][it][0],inner)*1e5, VO850_box=m(V['vo'][it][0],box)*1e5, VO850_ann=m(V['vo'][it][0],ann)*1e5,
      DIV200_r500=m(V['d'][it][2],r500)*1e5, DIV200_box=m(V['d'][it][2],box)*1e5,
      U200_ann=m(u[2],ann), V200_ann=m(v[2],ann)))
a=pd.DataFrame(rows).set_index('time')
a.to_csv(paths.RESULTS/'atm_hourly.csv')
six=a.loc[a.index.hour%6==0]
pd.set_option('display.width',250)
print(six.drop(columns=['lat','lon','U200_ann','V200_ann']).loc[:'2026-04-13 18'].round(1).to_string())
# stage means
st={'pre-RI (9 Apr 00-21Z)':('2026-04-09 00','2026-04-09 23'),'Stage1 steady RI (10/00-11/11Z)':('2026-04-10 00','2026-04-11 11'),
    'Stage2 explosive (11/12-12/18Z)':('2026-04-11 12','2026-04-12 18'),'post-peak (12/19-14/23Z)':('2026-04-12 19','2026-04-14 23')}
print()
print(pd.DataFrame({k:a.loc[s:e].mean() for k,(s,e) in st.items()}).T.drop(columns=['lat','lon']).round(2).to_string())
# hourly timing of shear drop
x=a.VWS_ann.rolling(6,center=True).mean()
print('\nfirst hour annulus shear (6h smoothed) < 4 m/s:', x[x<4].index[0], ' <3:', x[x<3].index[0])
