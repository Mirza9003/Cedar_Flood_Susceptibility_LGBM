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

# --- Workflow (detailed; shared with notebook workflow_diagram) ---
def draw_workflow_diagram():
    """Detailed automated GIS + ML workflow: inputs -> processing stages
    (with parameters) -> intermediate/final products, tagged by objective."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    # phase colours: GIS preparation / sampling+evaluation / modelling / mapping
    GIS, SAMP, ML, MAP = '#3C5488', '#00A087', '#C0392B', '#1E7A34'
    fig, ax = plt.subplots(figsize=(14, 9.2))
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    ax.set_xlim(0, 140); ax.set_ylim(0, 92); ax.axis('off')

    ax.text(70, 90.2, 'Automated GIS + machine-learning workflow — Cedar River Basin flood susceptibility',
            ha='center', va='center', fontsize=14.5, weight='bold', color='#111111')
    ax.text(70, 87.6, 'Single Colab notebook, Run All  ·  nine GIS conditioning factors (no precipitation variable)  ·  fixed settings, no tuning search',
            ha='center', va='center', fontsize=10, color='#444444')

    # lane headers
    for x, w, t in [(2, 30, 'INPUTS  (Drive: Caglar_SEES/INPUT)'),
                    (38, 58, 'PROCESSING  —  notebook functions, in run order'),
                    (102, 36, 'PRODUCTS  (Drive: Caglar_SEES/OUTPUT)')]:
        ax.add_patch(FancyBboxPatch((x, 84.2), w, 2.6, boxstyle='round,pad=0.15,rounding_size=0.5',
                                    fc='#111111', ec='none'))
        ax.text(x + w/2, 85.5, t, ha='center', va='center', fontsize=9.5, weight='bold', color='white')

    def box(x, y, w, h, title, body, edge, title_size=10, body_size=8.6, fc='white'):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.15,rounding_size=0.7',
                                    fc=fc, ec=edge, lw=1.6))
        ax.text(x + w/2, y + h - 1.7, title, ha='center', va='center',
                fontsize=title_size, weight='bold', color=edge)
        ax.text(x + w/2, y + (h - 3.4)/2, body, ha='center', va='center',
                fontsize=body_size, color='#222222', linespacing=1.45)

    def arrow(x1, y1, x2, y2, rad=0.0):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='->', mutation_scale=15,
                                     color='#333333', lw=1.5, shrinkA=2, shrinkB=2,
                                     connectionstyle=f'arc3,rad={rad}'))

    # ---- input boxes (left lane) ----
    box(2, 70, 30, 12.5, 'Nine GIS conditioning factors',
        '10 aligned rasters, 30 m, EPSG:32615\n8,643 × 9,950 cells · 22,517,332 valid\nelevation · slope · aspect (N/E) · curvature\nTWI · NDVI · dist. river / drainage / roads', GIS)
    box(2, 55, 30, 12.5, 'Sentinel-1 flood inventory',
        'Observed labels, 3 events\nSep 2016 · Sep 2018 · Mar 2019\n3,127 flood / 7,414 non-flood\n10,541 locations (reused)', SAMP)
    box(2, 40, 30, 12.5, 'Basin + subwatersheds',
        'WBD HUC8 polygons (6 units)\nUpper / Middle / Lower Cedar\nShell Rock · Winnebago · West Fork', GIS)
    box(2, 25, 30, 12.5, 'Fixed run configuration',
        'seed 42 · 25 km blocks · 5 folds\nLightGBM: 400 trees, lr 0.05, 31 leaves\nthreshold rule: Youden J (out-of-fold)\nmetric: ROC-AUC (stated in advance)', ML)

    # ---- processing stages (centre lane), matching README steps 1-7 ----
    stages = [
        (73.5, '1 · Audit the inputs — prepare_predictors()  [Objective 1]',
         'dimensions, cell size, valid cells, value ranges for every raster;\nSpearman predictor correlations before any modelling', GIS),
        (64.0, '2 · Sample the inventory — build_samples()',
         'extract the nine factors at 10,541 labelled locations\n(10,540 modelled; 1 point falls on nodata)', SAMP),
        (54.5, '3 · Split by space, not by chance',
         '25 km spatial blocks → 52 blocks assigned to 5 folds\ntraining and test locations geographically separated', SAMP),
        (45.0, '4 · Train four models, identical folds — train_evaluate()  [Obj. 2]',
         'LightGBM (400 trees, lr 0.05, 31 leaves, fixed) vs logistic regression\nvs frequency-ratio GIS index vs null / majority baseline', ML),
        (35.5, '5 · Evaluate out-of-fold',
         'ROC-AUC · average precision · precision / recall / F1 · confusion matrix\nYouden-J threshold t* = 0.077 · 50 km block-size sensitivity check', ML),
        (26.0, '6 · Predict the basin — predict_map()  [Objective 3]',
         'trained LightGBM applied tile by tile to 22.5 million cells\n30 m susceptibility score (0–1) + classified raster', MAP),
        (16.5, '7 · Summarise by subwatershed — summarize()',
         'mean score and % of area above threshold for each HUC8 unit\nmap figure + GEE app script for hosting the raster', MAP),
    ]
    for y, title, body, c in stages:
        box(38, y, 58, 8.2, title, body, c, title_size=10.2, body_size=8.8)
    for i in range(len(stages) - 1):
        arrow(67, stages[i][0], 67, stages[i+1][0] + 8.2)

    # input -> stage arrows
    arrow(32, 76, 38, 77.5)          # factors -> audit
    arrow(32, 61, 38, 68)            # inventory -> sample
    arrow(8, 40, 44, 16.5, rad=0.32)  # HUC8 -> summarise (routed below)
    arrow(32, 35, 38, 47, rad=-0.12)   # config -> train

    # ---- product boxes (right lane) ----
    box(102, 70, 36, 12.5, 'Audit products',
        'raster_audit.csv\npredictor_preview.png\npredictor_correlations_*.csv / heatmap', GIS, fc='#F2F5FA')
    box(102, 55, 36, 12.5, 'Sample + fold table',
        'samples_with_predictors.csv\n10,540 rows × nine factors\nblock + fold assignment per point', SAMP, fc='#EFF8F5')
    box(102, 40, 36, 12.5, 'Evaluation products',
        'model_metrics_spatial_cv.csv · ROC curves\nconfusion_matrix.csv / .png\npermutation_importance.csv · sensitivity', ML, fc='#FDF1EF')
    box(102, 25, 36, 12.5, 'Susceptibility map',
        'flood_susceptibility_lightgbm.tif\nsingle-band float32, 30 m, EPSG:32615\n+ classified GeoTIFF (GEE-ready)', MAP, fc='#EFF7F0')
    box(102, 10, 36, 12.5, 'Summary + hosting',
        'subwatershed_summary.csv\nsusceptibility_and_inventory_map.png\ngee_app.js (host in Google Earth Engine)', MAP, fc='#EFF7F0')

    arrow(96, 77.5, 102, 76)
    arrow(96, 68, 102, 61)
    arrow(96, 44, 102, 46)
    arrow(96, 30, 102, 31)
    arrow(96, 20.5, 102, 16)

    # legend (two rows, inside centre lane)
    items=[(GIS,'GIS preparation'),(SAMP,'Sampling + spatial design'),
           (ML,'Modelling + evaluation'),(MAP,'Mapping + summary')]
    for i,(c,t) in enumerate(items):
        lx=40+(i%2)*29; ly=12.6-(i//2)*3.4
        ax.add_patch(FancyBboxPatch((lx,ly),3.0,2.0,boxstyle='round,pad=0.05,rounding_size=0.4',fc=c,ec='none'))
        ax.text(lx+3.7,ly+1.0,t,va='center',fontsize=8.8,color='#222222')
    ax.text(70, 7.5, 'Every figure and table is regenerated by code in the notebook — no figure files are loaded from Drive.',
            ha='center', fontsize=9.5, style='italic', color='#444444')
    ax.text(70, 4.6, 'Reused: Sentinel-1 inventory, aligned factor stack, HUC8 boundaries.   Produced here: evaluation design, four models, 30 m map, summaries.',
            ha='center', fontsize=9.5, color='#444444')
    fig.tight_layout()
    return fig
fig=draw_workflow_diagram(); fig.savefig(A+'workflow.svg',format='svg'); plt.close(fig)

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
