import urllib.request,urllib.parse,json
from pathlib import Path
r=Path(__file__).resolve().parent
url='https://earth-search.aws.element84.com/v1/search'
for y in [2020,2025]:
 q=urllib.parse.urlencode({'collections':'sentinel-2-l2a','bbox':'119.84,-8.53,119.92,-8.44','datetime':f'{y}-08-15T00:00:00Z/{y}-09-30T23:59:59Z','limit':100})
 with urllib.request.urlopen(url+'?'+q,timeout=45) as response:j=json.load(response)
 (r/f'stac-{y}.json').write_text(json.dumps(j,indent=2))
