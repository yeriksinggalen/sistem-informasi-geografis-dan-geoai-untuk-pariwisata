import os,sys
from pathlib import Path
from qgis.core import *
from qgis.PyQt.QtXml import QDomDocument
r=Path(__file__).resolve().parent
app=QgsApplication([],False);app.initQgis();p=QgsProject.instance();assert p.read(str(r/'Labuan-Bajo.qgz'))
assert len(p.mapLayers())==8 and all(l.isValid() for l in p.mapLayers().values())
assert len(p.layoutManager().layouts())==2
for lay in p.layoutManager().layouts():
 maps=[i for i in lay.items() if isinstance(i,QgsLayoutItemMap)]
 assert len(maps)==4 and all(x.layers() for x in maps)
 for q in lay.items():
  if isinstance(q,QgsLayoutItemPicture):assert Path(q.picturePath()).is_file(),q.picturePath()
 print(lay.name(),len(maps),'valid')
for t in r.glob('*.qpt'):
 d=QDomDocument();assert d.setContent(t.read_text())[0]
 ll=QgsPrintLayout(p);ct=QgsReadWriteContext();ct.setPathResolver(QgsPathResolver(str(r/'Labuan-Bajo.qgz')));items,ok=ll.loadFromTemplate(d,ct);assert ok
 assert len([x for x in ll.items() if isinstance(x,QgsLayoutItemMap)])==4
 print(t.name,'loaded')
print('PASS',Qgis.QGIS_VERSION);sys.stdout.flush();os._exit(0)
