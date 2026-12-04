"""Ported from analysis script fig1_world.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
import json, scipy.io
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patches as mp
from matplotlib.path import Path; from matplotlib.patches import PathPatch, ConnectionPatch
from matplotlib.colors import BoundaryNorm, ListedColormap
plt.rcParams.update({'font.size':9,'savefig.bbox':'tight'})
trk=track()
# ---------- data ----------
nc=scipy.io.netcdf_file(str(paths.ETOPO),'r',mmap=False)
blat=nc.variables['latitude'][:].copy(); blon=nc.variables['longitude'][:].copy(); alt=nc.variables['altitude'][:].astype(float); nc.close()
gj=json.load(open(paths.NE_LAND))
polys=[f['geometry']['coordinates'] for f in gj['features'] if f['geometry']['type']=='Polygon']
for f in gj['features']:
    if f['geometry']['type']=='MultiPolygon': polys+=f['geometry']['coordinates']
def land_patches(ax,offsets,fc,ec,lw,z=3):
    for rings in polys:
        for off in offsets:
            verts=[];codes=[]
            for r in rings:
                r=np.asarray(r); r=r+[off,0]
                verts+=r.tolist(); codes+=[Path.MOVETO]+[Path.LINETO]*(len(r)-2)+[Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts,codes),fc=fc,ec=ec,lw=lw,zorder=z))
fig=plt.figure(figsize=(7.2,10.6))
gs=fig.add_gridspec(2,1,height_ratios=[1,2.25],hspace=.16)
# ---------- (a) world ----------
a=fig.add_subplot(gs[0])
depth=np.where(alt<0,-alt,np.nan)
lev=[0,200,1000,2000,3000,4000,5000,6000,8000,11000]
cmap=ListedColormap(plt.cm.Blues(np.linspace(.12,.95,len(lev)-1))); norm=BoundaryNorm(lev,cmap.N)
for off in (0,360):
    m=a.pcolormesh(blon+off,blat,depth,cmap=cmap,norm=norm,shading='auto',rasterized=True,zorder=1)
land_patches(a,(0,360),'#d9d3c7','#6b6b6b',.25)
X0,X1,Y0,Y1=140,165,5,32
a.add_patch(mp.Rectangle((X0,Y0),X1-X0,Y1-Y0,fill=False,ec='red',lw=1.6,zorder=6))
a.plot(trk.lon,trk.lat,color='red',lw=1.2,zorder=7)
a.text(172,36,'Western\nNorth Pacific',fontsize=7.5,fontweight='bold',ha='center',va='bottom',color='#08306b',zorder=8,bbox=dict(fc='white',ec='none',alpha=.8,pad=1.5))
a.set_xlim(30,390); a.set_ylim(-60,75); a.set_aspect('equal')
xt=np.arange(60,391,60); a.set_xticks(xt); a.set_xticklabels([f'{int(x%360)}°E' if 0<x%360<180 else ('180°' if x%360==180 else (f'{int(360-x%360)}°W' if x%360>180 else '0°')) for x in xt])
yt=[-60,-30,0,30,60]; a.set_yticks(yt); a.set_yticklabels([f'{abs(y)}°{"N" if y>0 else ("S" if y<0 else "")}' for y in yt])
a.tick_params(labelsize=8); a.grid(alpha=.25,lw=.4,zorder=2)
a.set_title('(a) Global setting and study region',loc='center',fontweight='bold',fontsize=9.5)
cb=fig.colorbar(m,ax=a,orientation='vertical',fraction=.025,pad=.015,ticks=[0,1000,2000,4000,6000,8000]); cb.ax.invert_yaxis()
cb.set_label('Ocean depth (m)',fontweight='bold',fontsize=8); cb.ax.tick_params(labelsize=7)
# ---------- (b) zoom (as before) ----------
b=fig.add_subplot(gs[1])
O=File(paths.OSTIA_MAP); land=np.isnan(O.read('analysed_sst')[0]); la,lo=O.read('latitude'),O.read('longitude')
b.set_facecolor('#eef4f8')
b.contourf(lo,la,land.astype(float),levels=[.5,1.5],colors='#555')
cls=[(0,34,'TD (<34 kt)','#7fb3d5'),(34,64,'TS (34–63 kt)','#58d68d'),(64,130,'TY (64–129 kt)','#f5b041'),(130,999,'STY (≥130 kt)','#cb4335')]
b.plot(trk.lon,trk.lat,'-',color='k',lw=.8,zorder=2)
for lo_,hi_,lab,c in cls:
    mm=(trk.wind>=lo_)&(trk.wind<hi_); b.scatter(trk.lon[mm],trk.lat[mm],s=18,c=c,edgecolors='k',linewidths=.3,zorder=3,label=lab)
lead={'2026-04-09':(155.2,9.6),'2026-04-10':(155.2,8.3),'2026-04-11':(155.2,7.0),'2026-04-12':(153.4,10.9)}
for d in pd.date_range('2026-04-09','2026-04-20'):
    p=trk.loc[d]; k=str(d.date())
    if k in lead:
        x,y=lead[k]; b.annotate(d.strftime('%d Apr 00Z') if k!='2026-04-12' else '12 Apr',(p.lon,p.lat),xytext=(x,y),fontsize=7.5,fontweight='bold',zorder=4,va='center',arrowprops=dict(arrowstyle='-',lw=.5,color='#333'))
    else:
        b.text(p.lon+.45,p.lat-.15,d.strftime('%d Apr'),fontsize=7.5,fontweight='bold',zorder=4)
g=trk.iloc[0]; e=trk.iloc[-1]; pk=trk.loc['2026-04-12 18:00']
b.scatter(g.lon,g.lat,marker='*',s=190,c='yellow',edgecolors='k',zorder=5,label='Genesis (9 Apr 00Z)')
b.scatter(pk.lon,pk.lat,marker='D',s=60,c='#8e44ad',edgecolors='k',zorder=5,label='Peak, 154 kt (12 Apr 18Z)')
b.scatter(e.lon,e.lat,marker='X',s=95,c='k',zorder=5,label='Last record (20 Apr 00Z)')
b.add_patch(mp.Rectangle((140,5),20,15,fill=False,ec='red',lw=1.5,ls='--')); b.text(140.4,5.5,'Ocean/rain analysis domain (140–160°E, 5–20°N)',color='red',fontsize=7.5,fontweight='bold')
b.add_patch(mp.Rectangle((149.5,7.5),3.2,4.3,fill=False,ec='red',lw=1.8)); b.text(146.4,7.9,'RI region',color='red',fontsize=8,fontweight='bold')
b.text(142.0,13.3,'Guam',fontsize=7.5,style='italic',color='#222'); b.text(151.3,6.6,'Chuuk',fontsize=7.5,style='italic',color='#222')
b.set_xlim(X0,X1); b.set_ylim(Y0,Y1); b.set_aspect('equal')
b.set_xticks(range(140,166,5)); b.set_xticklabels([f'{x}°E' for x in range(140,166,5)]); b.set_yticks(range(5,33,5)); b.set_yticklabels([f'{y}°N' for y in range(5,33,5)])
b.grid(alpha=.3,lw=.5); b.legend(loc='upper left',fontsize=7.5,frameon=True,framealpha=.92)
for s in b.spines.values(): s.set_edgecolor('red'); s.set_linewidth(1.6)
b.set_title('(b) Track of Super Typhoon Sinlaku, 9–20 April 2026',loc='center',fontweight='bold',fontsize=9.5)
# connectors
for (xa,ya),(xb,yb) in [((X0,Y0),(0,1)),((X1,Y0),(1,1))]:
    fig.add_artist(ConnectionPatch(xyA=(xa,ya),coordsA=a.transData,xyB=(xb,yb),coordsB=b.transAxes,color='red',lw=.8,ls=(0,(4,3)),alpha=.9,zorder=20))
out=str(paths.FIGURES/'Figure1_track')
fig.savefig(out+'.png',dpi=1000); fig.savefig(out+'.pdf'); fig.savefig(out+'_preview.png',dpi=150)
print('saved')
