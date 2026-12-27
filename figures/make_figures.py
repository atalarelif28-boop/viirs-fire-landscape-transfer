"""Makale şekilleri (Fig. 1–5), İngilizce etiketli.

Kullanım:  python make_figures.py
Gerekli paketler: numpy, pandas, scipy, matplotlib

Girdiler (VERI_KLASORU içinde):
  SONUC_KLASORU (depodaki sonuclar/ klasörü):
    yeni_degisken_kat_sonuclari.csv - özellik kümelerinin kat bazında BA sonuçları (notebook 13. bölüm)
    ayni_grid_kat_sonuclari.csv     - aynı grid / aynı saat tasarımı, kat bazında BA (notebook 14. bölüm)
    ayni_grid_30gun_sonuclari.csv   - aynı grid 2–30 gün tasarımı, kat bazında BA (notebook 14. bölüm)
  VERI_KLASORU (depoda yok, kaynaklardan indirilir):
    fire_archive_SV-C2_827502.csv - FIRMS VIIRS arşivi
    TUR_ADM1.geojson - geoBoundaries il sınırları
Çıktılar CIKTI_KLASORU'ne PNG (300 dpi) ve PDF olarak yazılır.
"""
import os
VERI_KLASORU = "."      # FIRMS arşivi ve il sınırlarının bulunduğu klasör
SONUC_KLASORU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sonuclar")
CIKTI_KLASORU = "sekiller"
os.makedirs(CIKTI_KLASORU, exist_ok=True)

# ================= Fig. 1: calisma alani haritasi =================
import json,numpy as np,pandas as pd,matplotlib as mpl,matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle
from matplotlib.collections import PatchCollection
from matplotlib.colors import LogNorm,LinearSegmentedColormap
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'savefig.dpi':300,'axes.linewidth':.6})
g=json.load(open(os.path.join(VERI_KLASORU,'TUR_ADM1.geojson'),encoding='utf-8'))
d=pd.read_csv(os.path.join(VERI_KLASORU,'fire_archive_SV-C2_827502.csv'))
def polys(f):
    gm=f['geometry']; cs=gm['coordinates'] if gm['type']=='MultiPolygon' else [gm['coordinates']]
    return [np.array(p[0]) for p in cs]
LAND='#ecebe6'; SEA='#f5f8fb'; EDGE='#a9a9a3'; HI='#1f1f1f'
def draw_prov(ax,lw=.35,hl=True):
    for f in g['features']:
        n=f['properties']['shapeName']; key=hl and n in('Antalya','Muğla')
        for p in polys(f):
            ax.add_patch(Polygon(p,closed=True,fc=LAND,ec=EDGE,lw=lw,zorder=1))
    if hl:
        for f in g['features']:
            if f['properties']['shapeName'] in('Antalya','Muğla'):
                for p in polys(f): ax.add_patch(Polygon(p,closed=True,fc='none',ec=HI,lw=1.0,zorder=4))
fig=plt.figure(figsize=(6.8,3.15))
axb=fig.add_axes([0.065,0.17,0.70,0.78]); cax=fig.add_axes([0.80,0.20,0.012,0.36])
axa=fig.add_axes([0.785,0.62,0.205,0.30])
# (a) overview
axa.set_facecolor(SEA); draw_prov(axa,lw=.25,hl=False)
axa.add_patch(Rectangle((27.0,36.0),5.8,1.8,fc='none',ec='#d62828',lw=1.2,zorder=5))
axa.set_xlim(25.6,45); axa.set_ylim(35.7,42.3); axa.set_aspect(1/np.cos(np.radians(39)))
axa.set_xticks([]); axa.set_yticks([]); axa.set_title('Location in Türkiye',fontsize=7,loc='left',color='#333',pad=2)
for sp in axa.spines.values(): sp.set_linewidth(.5); sp.set_color('#777')
# (b) density
axb.set_facecolor(SEA); draw_prov(axb)
v=d[d.type==0].copy(); s=d[d.type==2].copy()
for t in (v,s):
    t['gx']=np.round(t.longitude/0.1)*0.1; t['gy']=np.round(t.latitude/0.1)*0.1
cv=v.groupby(['gx','gy']).size(); cs=s.groupby(['gx','gy']).size()
xe=np.round(np.arange(26.95,32.86,0.1),2); ye=np.round(np.arange(35.95,37.86,0.1),2)
Z=np.full((len(ye)-1,len(xe)-1),np.nan)
for (x,y),n in cv.items():
    i=int(round((y-36.0)/0.1)); j=int(round((x-27.0)/0.1))
    if 0<=i<Z.shape[0] and 0<=j<Z.shape[1]: Z[i,j]=n
cmap=LinearSegmentedColormap.from_list('o',['#fde4d2','#f6a26f','#e0561f','#9c2f08','#4d1603'])
pm=axb.pcolormesh(xe,ye,np.ma.masked_invalid(Z),cmap=cmap,norm=LogNorm(1,np.nanmax(Z)),zorder=2,alpha=.95,lw=0)
for f in g['features']:
    for p in polys(f): axb.add_patch(Polygon(p,closed=True,fc='none',ec='#8f8f8a',lw=.3,zorder=3))
for (x,y),n in cs.items():
    if n>=50: axb.add_patch(Rectangle((x-.05,y-.05),.1,.1,fc='none',ec='#1d4ed8',lw=1.1,zorder=5))
for f in g['features']:
    n=f['properties']['shapeName']
    if n in('Antalya','Muğla'):
        pass
import matplotlib.patheffects as pe
hal=[pe.withStroke(linewidth=2.2,foreground='white')]
axb.text(30.15,36.42,'ANTALYA',fontsize=7.5,fontweight='bold',color=HI,zorder=7,ha='center',path_effects=hal)
axb.text(28.55,36.42,'MUĞLA',fontsize=7.5,fontweight='bold',color=HI,zorder=7,ha='center',path_effects=hal)
axb.set_xlim(27.0,32.8); axb.set_ylim(36.0,37.8); axb.set_aspect(1/np.cos(np.radians(37)))
axb.set_xticks(range(27,33)); axb.set_xticklabels([f'{x}°E' for x in range(27,33)])
axb.set_yticks([36,36.5,37,37.5]); axb.set_yticklabels(['36.0°N','36.5°N','37.0°N','37.5°N'])
axb.tick_params(labelsize=7,length=2)

cb=fig.colorbar(pm,cax=cax); cb.set_label('Detections per cell',fontsize=7); cb.ax.tick_params(labelsize=6.5); cb.outline.set_linewidth(.4)
# legend in panel a area
from matplotlib.lines import Line2D
h=[Rectangle((0,0),1,1,fc='none',ec='#d62828',lw=1.2),Line2D([],[],color=HI,lw=1.0),Rectangle((0,0),1,1,fc='none',ec='#1d4ed8',lw=1.1)]
fig.legend(h,['Study area (inset)','Antalya and Muğla','Cell with ≥50 static-source detections'],
           loc='lower center',bbox_to_anchor=(0.42,0.0),ncol=3,fontsize=7,frameon=False,handlelength=1.4,columnspacing=1.6)
fig.savefig(os.path.join(CIKTI_KLASORU,'Fig1_study_area.png'),bbox_inches='tight',pad_inches=0.05); fig.savefig(os.path.join(CIKTI_KLASORU,'Fig1_study_area.pdf'),bbox_inches='tight',pad_inches=0.05)
print('Fig. 1 yazildi | cells veg',len(cv),'max',int(np.nanmax(Z)),'static>=50',int((cs>=50).sum()))

plt.close('all')

# ================= Fig. 2-4: sonuc grafikleri =================
import pandas as pd, numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
from scipy import stats
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,
 'axes.linewidth':0.6,'xtick.major.width':0.6,'ytick.major.width':0.6,'axes.edgecolor':'#444','xtick.color':'#333','ytick.color':'#333',
 'axes.labelcolor':'#222','savefig.dpi':300,'legend.frameon':False})
C=os.path.join(VERI_KLASORU,''); O=os.path.join(CIKTI_KLASORU,'')
SC=['Grid','0,5° blok','1,0° blok']; SCL=['Grid cells','0.5° blocks','1° blocks']
def ci(x):
    x=np.asarray(x); m=x.mean(); h=stats.t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x)); return m,m-h,m+h
def chance(ax): ax.axhline(.5,ls=(0,(4,3)),lw=.7,color='#888',zorder=0); 
def grid(ax): ax.yaxis.grid(True,lw=.4,color='#e5e5e5'); ax.set_axisbelow(True)
kat=pd.read_csv(os.path.join(SONUC_KLASORU,'yeni_degisken_kat_sonuclari.csv'))
# ---------- Fig 2
fig,ax=plt.subplots(figsize=(3.4,2.6))
ser=[('Bitki örtüsü','Vegetation fires','#257de0',-0.06),('Tüm veri','All detections (incl. static sources)','#f47230',0.06)]
for v,lab,col,dx in ser:
    r=[ci(kat[(kat.Veri==v)&(kat.Doğrulama==s)&(kat.Küme.str.startswith('A '))].BA) for s in SC]
    x=np.arange(3)+dx; m=[a[0] for a in r]
    ax.plot(x,m,color=col,lw=1.2,zorder=2)
    ax.errorbar(x,m,yerr=[[a[0]-a[1] for a in r],[a[2]-a[0] for a in r]],fmt='o',ms=4.5,color=col,mec='white',mew=.8,elinewidth=1,capsize=0,label=lab,zorder=3)
    ax.text(x[-1]+.08,m[-1],f'{m[-1]:.3f}',va='center',fontsize=7,color='#333')
chance(ax); grid(ax); ax.set_xticks(range(3)); ax.set_xticklabels(SCL); ax.set_xlim(-.4,2.55)
ax.set_ylim(.40,.80); ax.set_ylabel('Balanced Accuracy'); ax.text(-.35,.505,'chance',fontsize=6.5,color='#888',ha='left',va='bottom')
ax.legend(loc='upper right',fontsize=7,handletextpad=.3)
ax.set_title('Set A (weather + coordinates + month)',fontsize=8,loc='left',color='#222')
fig.tight_layout(); fig.savefig(O+'Fig2_grouping_scale.png'); fig.savefig(O+'Fig2_grouping_scale.pdf'); plt.close()
# ---------- Fig 3
sets=[('A ','A  Weather + coordinates + month','#9DC3EE'),('B ','B  A + landscape','#257de0'),
      ('C ','C  Weather + month (no coordinates)','#F7B58F'),('D ','D  C + landscape','#f47230'),('E ','E  Landscape + month','#3A9E6B')]
fig,ax=plt.subplots(figsize=(6.8,2.9)); off=np.linspace(-.28,.28,5)
v='Bitki örtüsü'
for (k,lab,col),dx in zip(sets,off):
    r=[ci(kat[(kat.Veri==v)&(kat.Doğrulama==s)&(kat.Küme.str.startswith(k))].BA) for s in SC]
    x=np.arange(3)+dx; m=[a[0] for a in r]
    ax.errorbar(x,m,yerr=[[a[0]-a[1] for a in r],[a[2]-a[0] for a in r]],fmt='o',ms=5,color=col,mec='white',mew=.8,elinewidth=1.1,capsize=0,label=lab,zorder=3)
chance(ax); grid(ax); ax.set_xticks(range(3)); ax.set_xticklabels(SCL); ax.set_ylim(.40,.82); ax.set_xlim(-.5,2.5)
ax.set_ylabel('Balanced Accuracy')
ax.legend(loc='center left',bbox_to_anchor=(1.01,.5),fontsize=7,handletextpad=.3,labelspacing=.8)
fig.tight_layout(); fig.savefig(O+'Fig3_feature_sets.png'); fig.savefig(O+'Fig3_feature_sets.pdf'); plt.close()
# ---------- Fig 5 (makalede Şekil 5: negatif tasarımları)
zk=pd.read_csv(os.path.join(SONUC_KLASORU,'ayni_grid_kat_sonuclari.csv')); s30=pd.read_csv(os.path.join(SONUC_KLASORU,'ayni_grid_30gun_sonuclari.csv'))
des=[('sh','Same hour,\nother cell'),('sc','Same cell,\n≥2 days'),('s30','Same cell,\n2–30 days')]
def sub(d,s,k):
    if d=='sh': t=zk[(zk.Veri=='Bitki örtüsü | aynı saat')]
    elif d=='sc': t=zk[(zk.Veri=='Bitki örtüsü | aynı grid')]
    else: t=s30[s30.Veri=='Aynı grid ±30 gün']
    t=t[(t.Doğrulama==s)&(t.Küme==k)].BA; return t
ks=[('Hava + ay + NDVI','Weather + month + NDVI','#257de0',-.1),('Yalnızca statik (kontrol)','Static only (control)','#f47230',.1)]
fig,axs=plt.subplots(1,3,figsize=(6.8,2.7),sharey=True)
for ax,s,sl in zip(axs,SC,SCL):
    for k,lab,col,dx in ks:
        xs,ms,lo,hi=[],[],[],[]
        for i,(d,_) in enumerate(des):
            t=sub(d,s,k)
            if len(t)==0: continue
            if t.std()==0: m=l=h=t.mean()
            else: m,l,h=ci(t)
            xs.append(i+dx); ms.append(m); lo.append(m-l); hi.append(h-m)
        ax.errorbar(xs,ms,yerr=[lo,hi],fmt='o',ms=5,color=col,mec='white',mew=.8,elinewidth=1.1,capsize=0,label=lab,zorder=3)
    chance(ax); grid(ax); ax.set_xticks(range(3)); ax.set_xticklabels([d[1] for d in des],fontsize=6.8)
    ax.set_title(sl,fontsize=8,loc='left',color='#222'); ax.set_xlim(-.5,2.5)
axs[0].set_ylabel('Balanced Accuracy'); axs[0].set_ylim(.40,.72)
h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='upper center',ncol=2,fontsize=7,bbox_to_anchor=(.55,1.0))
fig.tight_layout(rect=(0,0,1,.92)); fig.savefig(O+'Fig5_negative_designs.png'); fig.savefig(O+'Fig5_negative_designs.pdf'); plt.close()
print('Fig. 2, 3 ve 5 yazildi')

# ================= Fig. 4: grup bazinda permutasyon onemi =================
# Degerler notebook 15d ciktisindan (Tablo 7): 5 kat x 5 tekrar ortalamasi, BA dususu
imp = {  # grup: (D grid, D 1deg, B grid, B 1deg)
 'Land cover':(0.103,0.099,0.091,0.085), 'Topography':(0.105,0.093,0.092,0.079),
 'Human influence':(0.028,0.025,0.023,0.022), 'Weather':(0.015,0.005,0.015,0.002),
 'Month':(0.006,-0.001,0.006,-0.003), 'NDVI':(0.003,0.001,0.003,0.003), 'Coordinates':(None,None,0.004,-0.006)}
groups=list(imp)[::-1]
fig,axs=plt.subplots(1,2,figsize=(6.8,2.8),sharey=True)
for ax,(title,i0) in zip(axs,[('Set D (no coordinates)',0),('Set B (with coordinates)',2)]):
    y=np.arange(len(groups))
    for k,(lab,col,dy) in enumerate([('Grid cells','#9DC3EE',0.17),('1° blocks','#257de0',-0.17)]):
        vals=[imp[g][i0+k] for g in groups]
        for yi,v in zip(y,vals):
            if v is None: continue
            ax.barh(yi+dy,v,height=0.32,color=col,label=lab if yi==y[-1] else None,zorder=3)
    for yi,g in zip(y,groups):
        if imp[g][i0] is None: ax.text(0.002,yi,'not in model',va='center',fontsize=6.5,color='#888')
    ax.axvline(0,color='#444',lw=.6,zorder=4); ax.xaxis.grid(True,lw=.4,color='#e5e5e5'); ax.set_axisbelow(True)
    ax.set_yticks(y); ax.set_yticklabels(groups); ax.set_xlim(-0.012,0.115)
    ax.set_title(title,fontsize=8,loc='left',color='#222'); ax.set_xlabel('Drop in Balanced Accuracy when shuffled')
    ax.spines['left'].set_visible(False); ax.tick_params(axis='y',length=0)
h,l=axs[0].get_legend_handles_labels(); axs[1].legend(h,l,loc='lower right',fontsize=7)
fig.tight_layout(); fig.savefig(O+'Fig4_permutation_importance.png'); fig.savefig(O+'Fig4_permutation_importance.pdf'); plt.close()
print('Fig. 4 yazildi')
