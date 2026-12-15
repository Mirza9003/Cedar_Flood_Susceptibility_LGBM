import json, csv, math
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly, FancyBboxPatch, FancyArrowPatch
from matplotlib.collections import PatchCollection
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none'})
A='/home/hatch/workspace/caglar_github_repo/assets/'
OUT='/home/hatch/workspace/proactivity/2026-12-15-caglar-sees-completion/Caglar_SEES/OUTPUT/'
INP='/home/hatch/workspace/caglar_sees/INPUT/'
NPG=['#E64B35','#4DBBD5','#00A087','#3C5488','#F39B7F']
FLOOD=['#006837','#8DC63F','#ffff19','#ff991d','#ff1b1a']

# --- Hero: HUC8 choropleth of % above threshold + inventory points ---
gj=json.load(open(INP+'subwatersheds_huc8.geojson'))
sub=pd.read_csv(OUT+'subwatershed_summary.csv',dtype={'huc8':str})
sub['huc8']=sub['huc8'].str.zfill(8)
val=dict(zip(sub.huc8,sub.pct_above_threshold)); nm=dict(zip(sub.huc8,sub.name))
inv=pd.read_csv(INP+'flood_inventory_points.csv')
print(inv.columns.tolist())
fig,ax=plt.subplots(figsize=(10,7))
fig.patch.set_facecolor('white'); ax.set_facecolor('#f4f8f4')
from matplotlib.colors import LinearSegmentedColormap, Normalize
cmap=LinearSegmentedColormap.from_list('f',FLOOD); norm=Normalize(14,28)
for f in gj['features']:
    h=str(f['properties']['huc8']).zfill(8)
    geoms=[f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates']
    polys=[]
    for poly in geoms:
        ring=np.array(poly[0])[::8]
        polys.append(MplPoly(ring,closed=True))
    pc=PatchCollection(polys,facecolor=cmap(norm(val.get(h,15))),edgecolor='black',linewidth=1.2,alpha=.92)
    ax.add_collection(pc)
    ring=np.array(geoms[0][0]); cx,cy=ring[:,0].mean(),ring[:,1].mean()
    ax.text(cx,cy,f"{nm.get(h,'')}\n{val.get(h,0):.1f}%",ha='center',va='center',fontsize=9,weight='bold',
            color='white' if val.get(h,0)>22 else 'black',
            bbox=dict(boxstyle='round,pad=0.25',fc='black',ec='none',alpha=.25))
# inventory points: find coord cols
xc='utm_e'; yc='utm_n'
lc=[c for c in inv.columns if 'label' in c.lower() or c.lower() in ('flood','class','target')][0]
fl=inv[inv[lc]==1] if inv[lc].dtype!=object else inv[inv[lc].astype(str).str.lower().str.contains('flood') & ~inv[lc].astype(str).str.lower().str.contains('non')]
samp=fl.sample(min(900,len(fl)),random_state=42)
ax.scatter(samp[xc],samp[yc],s=3,c='#08306b',alpha=.55,linewidths=0,label='Observed flood locations (sample)')
ax.autoscale_view(); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Cedar River Basin — share of each subwatershed above the\nLightGBM susceptibility threshold (0.077)',fontsize=14,weight='bold')
sm=plt.cm.ScalarMappable(cmap=cmap,norm=norm); cb=fig.colorbar(sm,ax=ax,shrink=.75,pad=.01)
cb.set_label('% of subwatershed area above threshold')
ax.legend(loc='lower left',fontsize=9,framealpha=.95)
fig.tight_layout(); fig.savefig(A+'hero_subwatershed_map.svg',format='svg'); plt.close(fig)

# --- Workflow ---
steps=[('1 · INPUT\n9 factors · 10 rasters\n30 m · EPSG:32615','#3C5488'),
('2 · INVENTORY\nSentinel-1 flood points\n3,127 flood / 7,414 non-flood','#00A087'),
('3 · SPATIAL BLOCKS\n25 km blocks · 52 blocks\n5 folds · seed 42','#4DBBD5'),
('4 · MODELS\nLightGBM vs logistic\nfrequency-ratio · null','#E64B35'),
('5 · EVALUATION\nROC-AUC · AP · F1\nconfusion matrix','#F39B7F'),
('6 · OUTPUT MAP\n30 m susceptibility\nGEE-ready GeoTIFF','#006837')]
fig,ax=plt.subplots(figsize=(12,2.6)); ax.set_xlim(0,12); ax.set_ylim(0,2.6); ax.axis('off')
for i,(t,c) in enumerate(steps):
    x=.15+i*1.98
    ax.add_patch(FancyBboxPatch((x,.55),1.72,1.5,boxstyle='round,pad=0.06,rounding_size=0.12',fc=c,ec='black',lw=1.2))
    ax.text(x+.86,1.3,t,ha='center',va='center',color='white',fontsize=8.2,weight='bold')
    if i<5: ax.annotate('',xy=(x+1.94,1.3),xytext=(x+1.74,1.3),arrowprops=dict(arrowstyle='->',lw=2,color='black'))
ax.set_title('Automated GIS + machine-learning workflow (single Colab notebook, Run All)',fontsize=12,weight='bold')
fig.tight_layout(); fig.savefig(A+'workflow.svg',format='svg'); plt.close(fig)

# --- Metrics bars ---
m=pd.read_csv(OUT+'model_metrics_spatial_cv.csv')
labels={'lightgbm':'LightGBM','logistic':'Logistic\nregression','frequency_ratio':'Frequency-\nratio','null_majority':'Null /\nmajority'}
fig,axes=plt.subplots(1,3,figsize=(11,3.6),sharey=True)
for ax,col,title in zip(axes,['roc_auc','average_precision','f1'],['ROC-AUC','Average precision','F1 score']):
    vals=m[col].values
    bars=ax.bar([labels[x] for x in m.model],vals,color=NPG[:4],edgecolor='black')
    ax.set_title(title,weight='bold'); ax.set_ylim(0,1.08); ax.tick_params(labelsize=8)
    for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+.02,f'{v:.3f}',ha='center',fontsize=9,weight='bold')
    ax.spines[['top','right']].set_visible(False)
fig.suptitle('Spatially held-out performance (25 km blocks, 5 folds)',weight='bold',fontsize=13)
fig.tight_layout(); fig.savefig(A+'metrics.svg',format='svg'); plt.close(fig)

# --- Confusion + importance ---
fig,axes=plt.subplots(1,2,figsize=(11,4.2),gridspec_kw={'width_ratios':[1,1.35]})
cm=np.array([[6103,1310],[438,2689]]); pct=cm/cm.sum(axis=1,keepdims=True)*100
axes[0].imshow(pct,cmap=LinearSegmentedColormap.from_list('b',['#ffffff','#4DBBD5','#3C5488']),vmin=0,vmax=100)
for i in range(2):
    for j in range(2):
        axes[0].text(j,i,f'{cm[i,j]:,}\n{pct[i,j]:.1f}%',ha='center',va='center',fontsize=13,weight='bold',
                     color='white' if pct[i,j]>55 else 'black')
axes[0].set_xticks([0,1],['Predicted\nnon-flood','Predicted\nflood']); axes[0].set_yticks([0,1],['Actual\nnon-flood','Actual\nflood'])
axes[0].set_title('LightGBM confusion matrix\n(threshold 0.077)',weight='bold')
imp=pd.read_csv(OUT+'permutation_importance.csv').iloc[::-1]
nice={'slope_deg':'Slope','elevation_m':'Elevation','distance_to_drainage_m':'Distance to drainage','ndvi':'NDVI','distance_to_roads_m':'Distance to roads','profile_curvature':'Profile curvature','distance_to_river_m':'Distance to river','twi':'TWI','aspect_northness':'Aspect northness','aspect_eastness':'Aspect eastness'}
axes[1].barh([nice.get(x,x) for x in imp.factor],imp.importance_mean,xerr=imp.importance_sd,color='#00A087',edgecolor='black',error_kw={'capsize':3})
axes[1].set_xlabel('Permutation importance (drop in ROC-AUC)'); axes[1].set_title('What drives the model?',weight='bold')
axes[1].spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig(A+'confusion_importance.svg',format='svg'); plt.close(fig)

# --- Subwatershed bars ---
s=sub.sort_values('pct_above_threshold')
fig,ax=plt.subplots(figsize=(9,3.8))
bars=ax.barh(s.name,s.pct_above_threshold,color=cmap(norm(s.pct_above_threshold)),edgecolor='black')
for b,v in zip(bars,s.pct_above_threshold): ax.text(v+.4,b.get_y()+b.get_height()/2,f'{v:.1f}%',va='center',weight='bold')
ax.set_xlabel('% of area above susceptibility threshold (0.077)'); ax.set_xlim(0,31)
ax.set_title('Subwatershed susceptibility summary (HUC8)',weight='bold'); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig(A+'subwatershed_bars.svg',format='svg'); plt.close(fig)

# --- Predictor snapshots (north-up imshow with true extent/aspect; contourf flips rows) ---
import rasterio
gj=json.load(open(INP+'basin_boundary.geojson'))
def _rings(g):
    polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    return [np.array(pp[0]) for pp in polys]
boundary=[]
for f in gj['features']: boundary+=_rings(f['geometry'])
files=[('01_elevation_m.tif','Elevation',10),('02_slope_deg.tif','Slope',100),('06_twi.tif','TWI',100),
       ('07_ndvi.tif','NDVI',1000),('08_distance_to_river_m.tif','Distance to river',1),('09_distance_to_drainage_m.tif','Distance to drainage',1)]
fig,axes=plt.subplots(2,3,figsize=(11,8))
for ax,(fn,title,scale) in zip(axes.ravel(),files):
    with rasterio.open(INP+fn) as ds:
        a=ds.read(1,out_shape=(498,432)).astype(float); nd=ds.nodata
        extent=[ds.bounds.left,ds.bounds.right,ds.bounds.bottom,ds.bounds.top]
    a[a==nd]=np.nan; a/=scale
    lo,hi=np.nanpercentile(a,[2,98])
    im=ax.imshow(np.clip(a,lo,hi),cmap='viridis',origin='upper',extent=extent,aspect='equal',interpolation='nearest')
    ax.add_collection(PatchCollection([MplPoly(r[::10],closed=True) for r in boundary],facecolor='none',edgecolor='black',linewidth=0.8))
    ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3])
    ax.set_title(title,weight='bold',fontsize=11); ax.axis('off')
    fig.colorbar(im,ax=ax,shrink=0.75)
fig.suptitle('Predictor snapshots \u2014 aligned 30 m stack (8643 \u00d7 9950, EPSG:32615, north up)',weight='bold',fontsize=13)
fig.tight_layout(); fig.savefig(A+'predictor_snapshots.svg',format='svg'); plt.close(fig)
print('done')
