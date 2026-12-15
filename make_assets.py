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
    """Automated GIS + ML workflow diagram (straight orthogonal arrows only)."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    NAVY, TEAL, GREY = '#173A5E', '#0E7C7B', '#5B7183'
    fig, ax = plt.subplots(figsize=(14, 9))
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    ax.set_xlim(0, 140); ax.set_ylim(0, 90); ax.axis('off')
    ax.text(70, 88.3, 'Automated GIS + Machine-Learning Workflow', ha='center', va='center',
            fontsize=19, weight='bold', color=NAVY)
    ax.text(70, 85.4, 'Cedar River Basin flood susceptibility  ·  LightGBM  ·  nine GIS factors, no precipitation variable',
            ha='center', va='center', fontsize=10.5, color='#5B7183')
    for x, w, t, c in [(4, 34, 'INPUTS', NAVY), (52, 48, 'PROCESSING STAGES', TEAL), (106, 30, 'PRODUCTS', GREY)]:
        ax.text(x + w/2, 82.6, t, ha='center', va='center', fontsize=11, weight='bold', color=c)
        ax.plot([x+1, x+w-1], [81.4, 81.4], color=c, lw=1.4)
    def box(x, y, w, h, title, body, head, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.12,rounding_size=0.8',
                                    fc=fc, ec=head, lw=1.4))
        ax.add_patch(FancyBboxPatch((x, y+h-3.6), w, 3.6, boxstyle='round,pad=0.12,rounding_size=0.8',
                                    fc=head, ec=head, lw=1.4))
        ax.add_patch(plt.Rectangle((x, y+h-3.6), w, 1.2, fc=head, ec='none'))
        ax.text(x+w/2, y+h-1.8, title, ha='center', va='center', fontsize=9.5, weight='bold', color='white')
        ax.text(x+w/2, y+(h-3.6)/2, body, ha='center', va='center', fontsize=8.4, color='#222222', linespacing=1.5)
    def arrow(points):
        for (x1, y1), (x2, y2) in zip(points[:-1], points[1:]):
            last = (x2, y2) == points[-1]
            if last:
                ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='->', mutation_scale=16,
                                             color='#333333', lw=1.5, shrinkA=0, shrinkB=1))
            else:
                ax.plot([x1, x2], [y1, y2], color='#333333', lw=1.5, solid_capstyle='round')
    inputs = [
        (66, 'GIS FACTOR STACK', 'Elevation · slope · aspect
curvature · TWI · NDVI
distance to river / drainage / roads
10 rasters · 30 m · EPSG:32615'),
        (51, 'FLOOD INVENTORY', 'Sentinel-1 observed flooding
3,127 flood points
7,414 non-flood points
Sep 2016 · Sep 2018 · Mar 2019'),
        (36, 'BASIN BOUNDARIES', 'Watershed Boundary Dataset
6 HUC8 subwatersheds
Cedar River Basin'),
        (21, 'RUN CONFIGURATION', 'Seed 42 · fixed settings
25 km spatial blocks
50 km sensitivity check'),
    ]
    for y, t, b in inputs:
        box(4, y, 34, 13.5, t, b, NAVY, '#EAF0F6')
    stages = [
        ('1   AUDIT RASTER STACK', 'Dimensions · valid cells · missing values
range and alignment check'),
        ('2   SAMPLE PREDICTORS', 'Extract factor values at
flood / non-flood points'),
        ('3   SPATIAL BLOCK SPLIT', '25 km blocks · 52 blocks · 5 folds
held-out areas, seed 42'),
        ('4   TRAIN MODELS', 'LightGBM: 400 trees · lr 0.05 · 31 leaves
logistic · frequency-ratio · null baselines'),
        ('5   EVALUATE', 'ROC-AUC · average precision · F1
confusion matrix · Youden threshold 0.077'),
        ('6   PREDICT BASIN MAP', 'Apply LightGBM to 22.5 million cells
susceptibility score 0–1'),
        ('7   SUMMARISE + PUBLISH', 'HUC8 summary · figures and tables
Google Earth Engine app'),
    ]
    ys = []
    for i, (t, b) in enumerate(stages):
        y = 70.5 - i*9.3; ys.append(y)
        box(52, y, 48, 8.3, t, b, TEAL, '#E6F2F2')
    for i in range(6):
        arrow([(76, ys[i]), (76, ys[i+1]+8.3)])
    products = ['raster_audit.csv
predictor snapshots', 'sample table
10,541 points',
                'fold assignment
spatial blocks', 'trained models
fixed configuration',
                'metrics · confusion matrix
permutation importance', 'GEE-ready GeoTIFF
classified raster',
                'subwatershed summary
README + notebook']
    for y, b in zip(ys, products):
        box(106, y, 30, 8.3, 'OUTPUT', b, GREY, '#EEF1F3')
        arrow([(100, y+4.15), (106, y+4.15)])
    # straight orthogonal input arrows
    arrow([(38, 72.5), (45, 72.5), (45, ys[0]+4.15), (52, ys[0]+4.15)])
    arrow([(38, 57.5), (45, 57.5), (45, ys[1]+4.15), (52, ys[1]+4.15)])
    arrow([(38, 42.5), (48.5, 42.5), (48.5, ys[6]+4.15), (52, ys[6]+4.15)])
    arrow([(38, 27.5), (46.8, 27.5), (46.8, ys[3]+4.15), (52, ys[3]+4.15)])
    ax.text(21, 17.5, 'Reused inputs are documented
in the INPUT folder.', ha='center', va='center',
            fontsize=8.4, style='italic', color='#5B7183')
    ax.text(70, 7.2, 'All steps run from one Colab notebook. Figures are generated by code in the notebook; INPUT data are read from Drive.',
            ha='center', fontsize=9, style='italic', color='#5B7183')
    ax.text(70, 4.2, 'Objective 1: automated workflow   •   Objective 2: spatial evaluation   •   Objective 3: susceptibility map and subwatershed summary',
            ha='center', fontsize=9, weight='bold', color=NAVY)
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
