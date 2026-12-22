import json,xml.etree.ElementTree as ET, pathlib,csv,math,sys
from datetime import datetime, timezone, timedelta
P=pathlib.Path(__file__).parent; Q=P/'native';Q.mkdir(exist_ok=True)
C={'jakarta': ('Stasiun Jakarta Kota','Museum Wayang',(-6.1375828,106.8146203),(-6.1348145,106.8125091),32748),'semarang':('Stasiun Tawang','Museum Kota Lama',(-6.9654463,110.4270462),(-6.9694381,110.4308327),32749)}
def decode(s):
 i=lat=lon=0;out=[]
 while i<len(s):
  ds=[]
  for _ in range(2):
   shift=r=0
   while True:
    b=ord(s[i])-63;i+=1;r|=(b&31)<<shift;shift+=5
    if b<32:break
   ds.append(~(r>>1) if r&1 else r>>1)
  lat+=ds[0];lon+=ds[1];out.append([lon/1e6,lat/1e6])
 return out
def feature(t,c,p):return {'type':'Feature','geometry':{'type':t,'coordinates':c},'properties':p}
def save(name,fs): (Q/name).write_text(json.dumps({'type':'FeatureCollection','features':fs}))
def hav(a,b):
 x,y=map(math.radians,a);u,v=map(math.radians,b);return 6371000*2*math.asin(math.sqrt(math.sin((u-x)/2)**2+math.cos(x)*math.cos(u)*math.sin((v-y)/2)**2))
rows=[]
for city,(origin,dest,a,b,crs) in C.items():
 t=ET.parse(P/(city+'.osm')).getroot();nodes={x.get('id'):[float(x.get('lon')),float(x.get('lat'))] for x in t.findall('node')}; net=[]
 for w in t.findall('way'):
  tags={x.get('k'):x.get('v') for x in w.findall('tag')};h=tags.get('highway')
  if not h or h in {'construction','proposed','raceway','motorway','motorway_link'}:continue
  refs=[nodes.get(n.get('ref')) for n in w.findall('nd')]
  if len(refs)>=2 and all(refs):net.append(feature('LineString',refs,{'class':h}))
 r=json.loads((P/(city+'-valhalla.json')).read_text())['trip'];assert r['status']==0 and r['units']=='kilometers'
 coords=decode(r['legs'][0]['shape']);assert len(coords)>2
 offsets=(hav(a,coords[0][::-1]),hav(b,coords[-1][::-1]));print(city, len(net),r['summary']['length'],offsets)
 save(city+'-network.geojson',net);save(city+'-route.geojson',[feature('LineString',coords,{'distance_km':r['summary']['length']})]);save(city+'-markers.geojson',[feature('Point',list(a[::-1]),{'label':'A'}),feature('Point',list(b[::-1]),{'label':'B'})])
 rows.append({'city':city.title(),'origin':origin,'destination':dest,'routes_tested':1,'routes_returned':1,'modeled_network_km':r['summary']['length'],'modeled_time_s':round(r['summary']['time'],3),'origin_to_model_start_m':round(offsets[0],1),'destination_to_model_end_m':round(offsets[1],1),'provider':'FOSSGIS Valhalla pedestrian','retrieved_wib':datetime.fromtimestamp((P/(city+'-valhalla.json')).stat().st_mtime,timezone(timedelta(hours=7))).strftime('%Y-%m-%d %H:%M'),'limitation':'POI marker; not verified entrance; time and route model only'})
with open(P/'Ringkasan.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
