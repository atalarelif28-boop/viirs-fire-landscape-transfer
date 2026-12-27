"""Ek materyal sekilleri S1-S2 (Ingilizce). Kullanim: python make_supp.py
Girdi: fire_archive_SV-C2_827502.csv (VERI_KLASORU icinde)."""
import os,numpy as np,pandas as pd,matplotlib as mpl,matplotlib.pyplot as plt
VERI_KLASORU="."; CIKTI_KLASORU="sekiller"; os.makedirs(CIKTI_KLASORU,exist_ok=True)
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,
 'axes.linewidth':0.6,'savefig.dpi':300,'legend.frameon':False})
O=lambda n: os.path.join(CIKTI_KLASORU,n)
# S1: positive grid-hours per year
d=pd.read_csv(os.path.join(VERI_KLASORU,'fire_archive_SV-C2_827502.csv'))
d['t']=pd.to_datetime(d.acq_date+' '+d.acq_time.astype(str).str.zfill(4),format='%Y-%m-%d %H%M').dt.round('h')
d['gx']=np.round(d.longitude/0.1).astype(int); d['gy']=np.round(d.latitude/0.1).astype(int)
g=d.groupby(['gx','gy','t']).agg(veg=('type',lambda s:(s==0).any())).reset_index(); g['yr']=g.t.dt.year
g=g[g.yr<=2024]; tab=g.groupby('yr').veg.agg(['size','sum']); yrs=tab.index.values
fig,ax=plt.subplots(figsize=(5.2,2.6))
ax.bar(yrs,tab['sum'],color='#f47230',width=.72,label='With a vegetation-fire detection (type 0)',zorder=3)
ax.bar(yrs,tab['size']-tab['sum'],bottom=tab['sum'],color='#9aa3ad',width=.72,label='Static or offshore sources only (type 2/3)',zorder=3)
ax.yaxis.grid(True,lw=.4,color='#e5e5e5'); ax.set_axisbelow(True); ax.set_xticks(yrs); ax.tick_params(axis='x',labelsize=7)
ax.set_ylabel('Positive grid-hours'); ax.legend(loc='upper left',fontsize=7)
ax.text(2012,tab['size'].iloc[0]+25,'from 20 Oct',fontsize=6.5,color='#666',ha='center')
fig.tight_layout(); fig.savefig(O('FigS1_positives_per_year.png')); fig.savefig(O('FigS1_positives_per_year.pdf')); plt.close()
# S2: confusion matrix (grid-level spatial test, full data, Random Forest; report Table 4)
cm=np.array([[1646,365],[1204,2005]])
fig,ax=plt.subplots(figsize=(3.0,2.7))
from matplotlib.colors import LinearSegmentedColormap
cmap=LinearSegmentedColormap.from_list('b',['#eef4fc','#257de0'])
ax.imshow(cm/cm.sum(1,keepdims=True),cmap=cmap,vmin=0,vmax=1)
for i in range(2):
    for j in range(2):
        p=cm[i,j]/cm[i].sum(); ax.text(j,i,f'{cm[i,j]:,}\n({p:.0%})',ha='center',va='center',fontsize=8,color='white' if p>.55 else '#222')
ax.set_xticks([0,1]); ax.set_xticklabels(['No detection','Detection']); ax.set_yticks([0,1]); ax.set_yticklabels(['No detection','Detection'])
ax.set_xlabel('Predicted'); ax.set_ylabel('Observed (FIRMS)')
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
fig.tight_layout(); fig.savefig(O('FigS2_confusion_matrix.png'),bbox_inches='tight',pad_inches=.05); fig.savefig(O('FigS2_confusion_matrix.pdf'),bbox_inches='tight',pad_inches=.05); plt.close()
print(tab.T)
