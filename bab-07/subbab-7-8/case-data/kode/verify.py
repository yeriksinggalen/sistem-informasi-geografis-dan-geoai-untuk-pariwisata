from pathlib import Path
import os,sys, json
from qgis.core import *
from qgis.PyQt.QtXml import QDomDocument
from osgeo import gdal
import numpy as np
r=Path(__file__).resolve().parent;app=QgsApplication([],False);app.initQgis();p=QgsProject.instance();assert p.read(str(r/'Pulau-Lusi.qgz'))
assert len(p.mapLayers())==17 and all(x.isValid() for x in p.mapLayers().values())
ly=p.layoutManager().layouts()[0];assert len([i for i in ly.items() if isinstance(i,QgsLayoutItemMap)])==5
assert len([i for i in ly.items() if isinstance(i,QgsLayoutItemLegend)])==2
assert len([i for i in ly.items() if isinstance(i,QgsLayoutItemScaleBar)])==1
ctx=QgsReadWriteContext();ctx.setPathResolver(QgsPathResolver(str(r/'Pulau-Lusi.qgz')))
doc=QDomDocument();assert doc.setContent((r/'Pulau-Lusi-Layout.qpt').read_text())[0]
q=QgsPrintLayout(p);q.initializeDefaults();items,ok=q.loadFromTemplate(doc,ctx,True);assert ok and len(items)>15
def a(n):return gdal.Open(str(r/'hasil'/f'{n}.tif')).ReadAsArray()
m=a('Mask-bersama')==1;assert m.sum()==266533
for k in ('NDVI','MNDWI'):
 b=a(k+'-2020');c=a(k+'-2025');d=a('Delta-'+k);assert np.all(b[~m]==-9999) and np.all(c[~m]==-9999);assert np.max(np.abs(d[m]-(c[m]-b[m])))<2e-7
 print(k,'max delta error',np.max(np.abs(d[m]-(c[m]-b[m]))))
print('QGIS native reopened, valid layers',len(p.mapLayers()),'layout maps 5, QPT items',len(items),'common pixels',m.sum());sys.stdout.flush();p.clear();os._exit(0)
