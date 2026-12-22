from pathlib import Path
import os,sys,json
from qgis.core import *
from qgis.PyQt.QtXml import QDomDocument
from osgeo import gdal
import numpy as np
r=Path(__file__).resolve().parent;app=QgsApplication([],False);app.initQgis();p=QgsProject.instance();assert p.read(str(r/'Bromo.qgz'))
assert len(p.mapLayers())==10 and all(l.isValid() for l in p.mapLayers().values())
l=p.layoutManager().layouts()[0];assert len([i for i in l.items() if isinstance(i,QgsLayoutItemMap)])==5;assert len([i for i in l.items() if isinstance(i,QgsLayoutItemLegend)])==3;assert len([i for i in l.items() if isinstance(i,QgsLayoutItemScaleBar)])==1
ctx=QgsReadWriteContext();ctx.setPathResolver(QgsPathResolver(str(r/'Bromo.qgz')));doc=QDomDocument();assert doc.setContent((r/'Bromo-Layout.qpt').read_text())[0];q=QgsPrintLayout(p);q.initializeDefaults();items,ok=q.loadFromTemplate(doc,ctx,True);assert ok and len(items)>15
out=r/'hasil';z=np.load(out/'predictions.npz');a=np.load(out/'features.npz')
def read(n):return gdal.Open(str(out/f'{n}.tif')).ReadAsArray()
pred=read('Prediksi-RF');split=read('Pembagian-spasial');err=read('Agreement-holdout');ref=read('Referensi-kelompok')
assert np.array_equal(pred,z['pred']) and np.array_equal(split,z['split']);assert (split.ravel()[z['sampled']]==1).all();assert len(np.unique(z['sampled']))==28144;h,w=split.shape
row,col=np.indices((h,w));expected_holdout=(3*(col//100)+2*(row//100))%5==0
assert (expected_holdout[split==2]).all() and not expected_holdout[split==1].any()
test=split==2;assert test.sum()==118788
cm=np.zeros((5,5),dtype='int64');np.add.at(cm,(ref[test]-1,pred[test]-1),1);rep=json.load(open(out/'Agreement.json'));assert np.array_equal(cm,np.array(rep['cm']))
assert ((pred==ref)&test).sum()==np.trace(cm)==(err==1).sum();assert (err==2).sum()==test.sum()-np.trace(cm)
print('Valid layers',len(p.mapLayers()),'QPT items',len(items),'train samples',len(z['sampled']),'test pixels',test.sum(),'agreement',np.trace(cm)/test.sum());sys.stdout.flush();p.clear();os._exit(0)
