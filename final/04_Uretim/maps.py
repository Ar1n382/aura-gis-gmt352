from pathlib import Path
import csv, json
import geopandas as g
from shapely import wkt
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
out=Path("02_Haritalar")
z=g.read_file('../results/dec21.geojson')
rows=list(csv.DictReader(open('../data/ways.csv')))
w=g.GeoDataFrame([dict(zone_id=int(r['zone_id']),way_id=int(r['osm_way_id']),kind=r['class'],name=r['name'],geometry=wkt.loads(r['wkt'])) for r in rows],crs=4326)
roads=w[w.geom_type=='LineString'].copy()
b=w[w.geom_type=='Polygon'].copy()
roads['metres']=roads.to_crs(32636).length
s=roads.sort_values('metres',ascending=False).drop_duplicates('zone_id').copy()
s.geometry=s.geometry.interpolate(.5,normalized=True)
s=s[['zone_id','geometry']]
f=s[s.zone_id%10==0].copy()
for name,d in zip(['Cells_PM25','Buildings','Roads','Mobile_midpoints','Fixed'],[z,b,roads,s,f]):
 (out/(name+'.geojson')).write_text(d.to_json(drop_id=True))
z=z.to_crs(32636)
s,b,roads,f=[v.to_crs(32636) for v in (s,b,roads,f)]
c=z.geometry.centroid
def gaps(x):
 return np.array([x.distance(pt).min() for pt in c])
dist=gaps(f)
print('gaps',[(d,sum(dist>d)) for d in [100,150,200,250]])
print('by site',z[dist>150].groupby('district_name').size())
# same number of fixed stations, reassigned to mobile midpoints by greedy coverage
from scipy.spatial.distance import cdist
D=cdist(np.c_[c.x,c.y],np.c_[s.geometry.x,s.geometry.y])
avail=(D<=150)
unseen=np.ones(len(c),bool)
choice=[]
for i in range(len(f)):
 gain=avail[unseen].sum(axis=0)
 gain[choice]=-1
 j=gain.argmax()
 choice.append(j)
 unseen &= ~avail[:,j]
print('new gaps',unseen.sum())
alt=s.iloc[choice]
(out/'Alternative_50.geojson').write_text(alt.to_crs(4326).to_json(drop_id=True))
print(alt.groupby(alt.zone_id.sub(1)//100).size())
fig,(ax,ax2)=plt.subplots(1,2,figsize=(10,5.4),gridspec_kw={'width_ratios':[1.13,1]})
ink='#122e49'
for a in [ax,ax2]:
 a.set_aspect('equal')
 a.tick_params(left=False,bottom=False,labelleft=False,labelbottom=False)
 for edge in a.spines.values(): edge.set_color('#cbd6df')
 a.set_facecolor('#f5f8fa')
def scale(a,length,label):
 x0,x1=a.get_xlim();y0,y1=a.get_ylim()
 x=x0+.05*(x1-x0);y=y0+.045*(y1-y0)
 a.plot([x,x+length],[y,y],color=ink,lw=2)
 a.text(x+length/2,y+.018*(y1-y0),label,ha='center',color=ink,fontsize=10,backgroundcolor='white')
 a.text(.94,.94,'N ↑',transform=a.transAxes,ha='right',color=ink,weight='bold',backgroundcolor='white')
for name,grp in z.groupby('district_name'):
 grp.plot(ax=ax,color='#0c8284')
 x,y=grp.dissolve().centroid.iloc[0].coords[0]
 ax.annotate(name,(x,y),xytext=(0,18 if name!='Keçiören' else -25),textcoords='offset points',ha='center',color=ink,weight='bold',fontsize=11)
ax.margins(x=.24,y=.17)
scale(ax,2000,'2 km')
for v,kw in [(b,dict(color='#bdcbd6')),(roads,dict(color='#345269',linewidth=.85)),(s,dict(color='#008178',markersize=16)),(f,dict(color='#c74412',marker='^',markersize=65,edgecolor='white'))]:
 v[v.zone_id<=100].plot(ax=ax2,**kw)
ax2.margins(.105)
scale(ax2,200,'200 m')
ax.set_title('Ankara sample windows',color=ink,weight='bold')
ax2.set_title('Çankaya sample',color=ink,weight='bold')
fig.legend(handles=[Patch(color='#bdcbd6',label='Building'),Line2D([],[],color='#345269',label='Road'),Line2D([],[],color='#008178',marker='o',ls='',label='Mobile midpoint'),Line2D([],[],color='#c74412',marker='^',ls='',label='Fixed station')],loc='lower center',ncol=4,frameon=False,fontsize=11)
fig.tight_layout(rect=[0,.08,1,1])
fig.savefig(out/'Ankara.png',dpi=260,bbox_inches='tight')
fig,axs=plt.subplots(1,2,figsize=(9,4.5))
for a,layout,name in zip(axs,[f,alt],['Original placement','Alternative placement']):
 covered=gaps(layout)<=150
 sel=z.zone_id<=100
 z[sel].plot(ax=a,color=np.where(covered[sel],'#60b9ae','#e3e8ed'),edgecolor='white',linewidth=.9)
 layout[layout.zone_id<=100].plot(ax=a,color=ink,markersize=28)
 a.set_title(name+'  ('+str(covered[sel].sum())+'/96)',weight='bold',color=ink,fontsize=13)
 a.set_axis_off()
fig.legend(handles=[Patch(color='#60b9ae',label='Within 150 m'),Patch(color='#e3e8ed',label='Outside 150 m'),Line2D([],[],color=ink,marker='o',ls='',label='Fixed site')],loc='lower center',ncol=3,frameon=False,fontsize=12)
fig.tight_layout(rect=[0,.10,1,1])
fig.savefig(out/'Coverage.png',dpi=230,bbox_inches='tight')
audit=z[['zone_id','district_name']].copy()
audit['original_distance_m']=dist
audit['alternative_distance_m']=gaps(alt)
audit['original_150m']=dist<=150
audit['alternative_150m']=audit.alternative_distance_m<=150
audit.to_csv(out/'Coverage_474.csv',index=False,float_format='%.3f')
