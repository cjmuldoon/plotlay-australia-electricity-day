# Download Geoscience Australia Electricity_Infrastructure layers (0 substations, 1 major power stations, 2 power lines) as GeoJSON, paged.
# Usage: python3 -I fetch_ga.py <out dir>
import json, sys, urllib.request, urllib.parse, os
BASE = 'https://services.ga.gov.au/gis/rest/services/Electricity_Infrastructure/MapServer'
out = sys.argv[1]
for layer, name in ((0, 'substations'), (1, 'power_stations'), (2, 'power_lines')):
    feats, off = [], 0
    while True:
        q = urllib.parse.urlencode({'where': '1=1', 'outFields': '*', 'outSR': 4326, 'f': 'geojson', 'resultOffset': off, 'resultRecordCount': 1000, 'orderByFields': 'OBJECTID'})
        req = urllib.request.Request(f'{BASE}/{layer}/query?{q}', headers={'User-Agent': 'Mozilla/5.0'})
        d = json.load(urllib.request.urlopen(req, timeout=120))
        fs = d.get('features', [])
        feats += fs; off += len(fs)
        if not fs or len(fs) < 1000: break
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(out, name + '.geojson'), 'w'))
    print(name, len(feats))
