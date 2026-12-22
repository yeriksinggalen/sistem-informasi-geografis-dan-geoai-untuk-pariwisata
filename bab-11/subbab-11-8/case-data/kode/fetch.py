"""Public inputs for independent 11.8; run once manually; outputs current data, not an exact historical snapshot."""
import urllib.request,urllib.parse,json,time,pathlib
p=pathlib.Path(__file__).parent
UA={'User-Agent':'GeoAI educational example, manual bounded public data retrieval'}
for city,box,xy in [('jakarta','106.805,-6.145,106.821,-6.128',[(-6.1375828,106.8146203),(-6.1348145,106.8125091)]),('semarang','110.419,-6.973,110.435,-6.956',[(-6.9654463,110.4270462),(-6.9694381,110.4308327)])]:
 url='https://api.openstreetmap.org/api/0.6/map?bbox='+box
 with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=90) as f:(p/(city+'.osm')).write_bytes(f.read())
 time.sleep(2)
 payload={'locations':[{'lat':a,'lon':b} for a,b in xy],'costing':'pedestrian','units':'kilometers'}
 url='https://valhalla1.openstreetmap.de/route?'+urllib.parse.urlencode({'json':json.dumps(payload,separators=(',',':'))})
 with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60) as f:(p/(city+'-valhalla.json')).write_bytes(f.read())
 time.sleep(2)
