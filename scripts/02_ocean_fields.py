"""Ported from analysis script ocean_fields.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku.common import *          # numpy as np, pandas as pd, File, track, dist_km, ...
from sinlaku import paths
G=File(paths.GLORYS)
z=G.read('depth'); lat=G.read('latitude'); lon=G.read('longitude'); tt=times_from(G,'time')
T=G.read('thetao').astype(np.float32); S=G.read('so').astype(np.float32); MLD=G.read('mlotst').astype(np.float32)
print(T.shape, np.nanmin(T), np.nanmax(T), 'MLD', np.nanmin(MLD), np.nanmax(MLD))
nt,nz,ny,nx=T.shape
def d26_ohc_field(Tt):
    t0=Tt[0]; cold=(Tt<26)|np.isnan(Tt)
    k=np.argmax(cold,axis=0)                      # first cold/missing level
    anycold=cold.any(axis=0)
    km1=np.clip(k-1,0,nz-1)
    Tk=np.take_along_axis(Tt,k[None],0)[0]; Tk1=np.take_along_axis(Tt,km1[None],0)[0]
    zk=z[k]; zk1=z[km1]
    d26=zk1+(Tk1-26)/(Tk1-Tk)*(zk-zk1)
    d26=np.where(np.isnan(Tk),np.nan,d26)          # hit bottom/missing before 26C
    e=np.clip(np.nan_to_num(Tt-26,nan=0.0),0,None)
    zz=np.concatenate([[0.0],z]); ee=np.concatenate([e[:1],e],0)
    ohc=np.zeros((ny,nx))
    for i in range(nz):                            # layer between zz[i], zz[i+1]
        full=(i+1)<=(k)                            # both ends warm-ish (end index i+1 -> z level i)
        seg=0.5*(ee[i]+ee[i+1])*(zz[i+1]-zz[i])
        ohc+=np.where(i<k, seg, 0.0)
    # partial last segment from z[k-1] to d26
    part=0.5*e[km1.clip(0)].diagonal() if False else 0.5*np.take_along_axis(e,km1[None],0)[0]*(d26-zk1)
    ohc=ohc+np.where(k>=1,np.nan_to_num(part),0.0)
    ohc=np.where(np.isnan(d26),np.nan,ohc)        # warm to seabed (reef/shelf): OHC undefined
    ohc=np.where(t0<26,0.0,ohc); ohc=np.where(np.isnan(t0),np.nan,ohc)
    d26=np.where(t0<26,0.0,d26); d26=np.where(np.isnan(t0),np.nan,d26)
    return d26, 1026*3985*ohc/1e7
def ild_field(Tt,dT=0.2):
    i10=np.argmin(abs(z-10)); tr=Tt[i10]
    below=(Tt<tr-dT)
    k=np.argmax(below,axis=0); ok=below.any(axis=0)
    km1=np.clip(k-1,0,nz-1)
    Tk=np.take_along_axis(Tt,k[None],0)[0]; Tk1=np.take_along_axis(Tt,km1[None],0)[0]
    ild=z[km1]+(Tk1-(tr-dT))/(Tk1-Tk)*(z[k]-z[km1])
    return np.where(ok,ild,np.nan)
D26=np.full((nt,ny,nx),np.nan,np.float32); OHC=D26.copy(); ILD=D26.copy()
for i in range(nt):
    D26[i],OHC[i]=d26_ohc_field(T[i]); ILD[i]=ild_field(T[i])
BLT=ILD-MLD
# validate vectorized vs reference function on random points
rng=np.random.default_rng(0); errs=[]
for _ in range(300):
    i,j=rng.integers(ny),rng.integers(nx); d=rng.integers(nt)
    r=d26_ohc(T[d,:,i,j].astype(float),z)
    if not np.isnan(r[0]): errs.append((abs(r[0]-D26[d,i,j]),abs(r[1]-OHC[d,i,j])))
errs=np.array(errs); print('validation max abs err D26, OHC:', errs.max(0).round(4), 'n',len(errs))
np.savez_compressed(paths.RESULTS/paths.RESULTS/'ocean_fields.npz',D26=D26,OHC=OHC,ILD=ILD,MLD=MLD,BLT=BLT,SST=T[:,0],SSS=S[:,0],lat=lat,lon=lon,time=tt.values.astype('datetime64[s]').astype(np.int64))
print('saved; OHC range',np.nanmin(OHC),np.nanmax(OHC))
