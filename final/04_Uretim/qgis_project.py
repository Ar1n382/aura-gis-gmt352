from qgis.core import *
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1]/'02_Haritalar')
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
p.setCrs(QgsCoordinateReferenceSystem('EPSG:32636'))
p.setFilePathStorage(Qgis.FilePathType.Relative)
for n,title,colour,size in [('Cells_PM25','Daily PM2.5 (simulated, 21 Dec)','#88bbaa',0),('Buildings','OSM building fragments','#c4ced9',0),('Roads','OSM road segments','#29445b',.25),('Mobile_midpoints','Simulated mobile midpoints','#007568',1.5),('Fixed','Simulated fixed stations','#d14a14',3),('Alternative_50','Alternative sites (scenario)','#472485',3)]:
 l=QgsVectorLayer(str(Path(n+'.geojson').resolve()),title,'ogr')
 assert l.isValid(),n
 print(n,l.featureCount())
 if n=='Cells_PM25':
  ranges=[]
  for k,col in enumerate(['#266087','#389e9d','#a2cfb8','#f1d891','#e58b54','#b34440']):
   sym=QgsFillSymbol.createSimple({'color':col,'outline_color':'white','outline_width':'0.1'})
   ranges.append(QgsRendererRange(5+k*5,10+k*5,sym,str(5+k*5)+' – '+str(10+k*5)))
  l.setRenderer(QgsGraduatedSymbolRenderer('simulated_pm25',ranges))
 elif size==0: l.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color':colour,'outline_style':'no'})))
 elif size<1: l.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'color':colour,'width':str(size)})))
 else: l.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'name':'circle' if size<2 else 'triangle','size':str(size),'color':colour,'outline_color':'white','outline_width':'0.15'})))
 p.addMapLayer(l)
 if n in ('Alternative_50','Buildings','Mobile_midpoints','Roads','Fixed'): p.layerTreeRoot().findLayer(l.id()).setItemVisibilityChecked(False)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(480000,4415900,497000,4428700),p.crs()))
target=str(Path('AURA_Ankara.qgz').resolve())
assert p.write(target)
p.clear()
assert p.read(target)
assert len(p.mapLayers())==6 and p.crs().authid()=='EPSG:32636' and all(l.crs().authid()=='EPSG:4326' and l.isValid() for l in p.mapLayers().values())
print('verified')
