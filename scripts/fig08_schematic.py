"""Figure 8: schematic of the two-stage RI (numbers typed from the results tables)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sinlaku import paths
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patches as mp
plt.rcParams.update({'font.size':9,'figure.dpi':150,'savefig.bbox':'tight'})
fig,ax=plt.subplots(figsize=(8.6,4.3)); ax.axis('off'); ax.set_xlim(0,100); ax.set_ylim(0,52)
def box(x,y,w,h,txt,fc,ec='k',fs=7.6,bold=False):
    ax.add_patch(mp.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.6',fc=fc,ec=ec,lw=.8))
    ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,fontweight='bold' if bold else 'normal',wrap=True)
def arr(x1,y1,x2,y2,c='k',ls='-'):
    ax.annotate('',(x2,y2),(x1,y1),arrowprops=dict(arrowstyle='-|>',color=c,lw=1.1,ls=ls))
ax.text(23,50,'Stage 1: steady RI (10 Apr 00Z – 11 Apr 12Z)',ha='center',fontsize=9,fontweight='bold',color='#8a6d00')
ax.text(75,50,'Stage 2: explosive RI (11 Apr 12Z – 12 Apr 18Z)',ha='center',fontsize=9,fontweight='bold',color='#a93226')
ax.plot([50,50],[2,48],color='grey',ls=':',lw=1)
box(1,36,21,8,'Quasi-stationary storm\n≈3 kt; 51 h within 100 km\nof 8.2°N, 151.1°E','#fdf2d0',fs=7.2)
box(26,36,21,8,'Self-induced mixing\nand upwelling: OHC −31%,\nSST −0.8 °C (MLD ≈30 m)','#d6eaf8',fs=7.2)
box(2,21,19,8,'Moderate shear\n≈5 m s$^{-1}$;\nno closed eyewall','#fdf2d0')
box(26,21,20,8,'Curved band → partial\nring (32 km) by 11 Apr\n→ ≈30–35 kt per 24 h','#fdf2d0')
box(10,5,30,8,'Enthalpy flux sustained by rising wind\n(ERA5 LH+SH ≈340 W m$^{-2}$)','#e8f6f3')
arr(22.5,40,26,40); arr(21,25,26,25); arr(36,36,36,29.5,c='#2471a3',ls='--'); arr(25,13.5,30,20.5,c='#148f77')
box(54,36,19,8,'Shear halves\n≈5 → ≈2 m s$^{-1}$\n(all annulus radii)','#fadbd8')
box(78,35.5,20,9,'Eyewall closes, contracts\n38 → 22–26 km (89 GHz):\nheating in high-inertial-\nstability core','#fadbd8')
box(54,21,19,8,'Storm accelerates\n5–9 kt: shorter residence\nover each cooled patch','#fadbd8')
box(78,21,20,8,'Explosive RI +64 kt / 24 h\nrain ring closes\n(asymmetry 0.8 → 0.5)','#f5b7b1',bold=True)
box(60,5,34,8,'Ocean brake persists: OHC −38%, SST −1.3 °C\nERA5 LH+SH falls to ≈290 W m$^{-2}$','#d6eaf8')
arr(73,40,78,40); arr(88,36,88,29.5); arr(73,25,78,25); arr(77,13.5,84,20.5,c='#2471a3',ls='--')
arr(46,40,54,40,c='grey')
ax.text(1,1,'Solid: favourable pathway   Dashed blue: negative ocean feedback',fontsize=7,color='#444')
out=str(paths.FIGURES/'Figure8_schematic'); fig.savefig(out+'.png',dpi=1000); fig.savefig(out+'.pdf'); fig.savefig(out+'_preview.png',dpi=150); plt.close(); print('ok')
