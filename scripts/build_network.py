# Build data/interconnectors.csv (with WKT routes from GA power line geometry) and data/transmission.geojson (GA lines, simplified).
# Usage: python3 -I build_network.py <base dir>
import sys, json, csv, math
from shapely.geometry import LineString, shape, mapping
B = sys.argv[1]
lines = json.load(open(f'{B}/raw/ga/power_lines.geojson'))['features']
subs = [f['properties'] for f in json.load(open(f'{B}/raw/ga/substations.geojson'))['features']]
by_name = {}
for f in lines: by_name.setdefault(f['properties']['feature_name'], f)
def sub(name, state):
    s = next(p for p in subs if p['feature_name'] == name and p['state'] == state)
    return (s['longitude'], s['latitude'])
def d2(a, b): return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

# HVDC links as GA names them (GA records Basslink as 400 kV, Murraylink as 220 kV, Directlink as 132 kV)
HVDC = {'Basslink-Loy Yang to Basslink-George Town', 'Monash to Red Cliffs Terminal', 'Mullumbimby to Bungalora'}

IC = [  # key, plain name, from, to, positive direction, start substation, end substation, GA line chain
    ('NSW1-QLD1', 'NSW to Queensland (QNI)', 'NSW1', 'QLD1', 'Positive MWFLOW = NSW to Queensland', ('Armidale', 'NSW'), ('Bulli Creek', 'QLD'), ['Armidale to Dumeresq', 'Bulli Creek to Dumaresq']),
    ('N-Q-MNSP1', 'NSW to Queensland (Terranora, Directlink)', 'NSW1', 'QLD1', 'Positive MWFLOW = NSW to Queensland', ('Mullumbimby', 'NSW'), ('Terranora', 'NSW'), ['Mullumbimby to Bungalora', 'Bungalora to Terranora', 'Terranora to Mudgeeraba']),
    ('VIC1-NSW1', 'Victoria to NSW (VNI)', 'VIC1', 'NSW1', 'Positive MWFLOW = Victoria to NSW', ('South Morang', 'VIC'), ('Jindera', 'NSW'), ['Dederang to South Morang', 'Dederang to Wodonga', 'Wodonga Terminal to Jindera']),
    ('V-SA', 'Victoria to South Australia (Heywood)', 'VIC1', 'SA1', 'Positive MWFLOW = Victoria to South Australia', ('Heywood', 'VIC'), ('South East', 'SA'), ['Heywood to South East']),
    ('V-S-MNSP1', 'Victoria to South Australia (Murraylink)', 'VIC1', 'SA1', 'Positive MWFLOW = Victoria to South Australia', ('Red Cliffs', 'VIC'), ('Monash', 'SA'), ['Monash to Red Cliffs Terminal']),
    ('T-V-MNSP1', 'Tasmania to Victoria (Basslink)', 'TAS1', 'VIC1', 'Positive MWFLOW = Tasmania to Victoria', ('George Town', 'TAS'), ('Loy Yang', 'VIC'), ['Basslink-Loy Yang to Basslink-George Town', 'Loy Yang Power Station to Basslink']),
]
def chain(start, end, names):
    pts = [start]
    for n in names:
        c = by_name[n]['geometry']['coordinates']
        c = [tuple(p[:2]) for p in c]
        if d2(c[-1], pts[-1]) < d2(c[0], pts[-1]): c = c[::-1]
        pts += c
    pts.append(end)
    ls = LineString(pts); tol = 0.0005
    while len(ls.coords) > 60:
        ls = LineString(pts).simplify(tol, preserve_topology=False); tol *= 1.6
    return ls

lim = {}
for x in csv.DictReader(open(f'{B}/data/interconnector_series.csv')):
    l = lim.setdefault(x['key'], {'exp': [], 'imp': [], 'mw': []})
    l['exp'].append(float(x['export_limit'])); l['imp'].append(float(x['import_limit'])); l['mw'].append(float(x['mw']))
with open(f'{B}/data/interconnectors.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['key', 'name', 'from_region', 'to_region', 'positive_direction', 'export_limit_min', 'export_limit_max', 'import_limit_min', 'import_limit_max', 'limit_note', 'route_source', 'wkt'])
    for k, name, fr, to, pos, s, e, names in IC:
        ls = chain(sub(*s), sub(*e), names)
        wkt = 'LINESTRING (' + ', '.join(f'{x:.4f} {y:.4f}' for x, y in ls.coords) + ')'
        L = lim[k]
        w.writerow([k, name, fr, to, pos, f"{min(L['exp']):.1f}", f"{max(L['exp']):.1f}", f"{min(L['imp']):.1f}", f"{max(L['imp']):.1f}",
                    'EXPORTLIMIT/IMPORTLIMIT from DISPATCHINTERCONNECTORRES, per interval in interconnector_series.csv. Export = limit in the positive direction; import is negative (limit in the reverse direction). They move with network conditions every 5 minutes.',
                    f"GA Electricity_Infrastructure power lines: {'; '.join(names)}; ends at GA substations {s[0]} and {e[0]}; simplified to {len(ls.coords)} points",
                    wkt])
        print(k, len(ls.coords), 'pts')

def cls(kv, name):
    if name in HVDC: return 'HVDC'
    return {500: '500', 330: '330', 275: '275', 220: '220', 132: '132'}.get(kv, 'other')
feats = []
for f in lines:
    p = f['properties']; kv = p['capacity_kv']
    if kv is not None and kv < 66: continue
    g = shape(f['geometry']).simplify(0.005, preserve_topology=False)
    if g.is_empty or g.length == 0: continue
    coords = [[round(x, 4), round(y, 4)] for x, y in g.coords]
    feats.append({'type': 'Feature', 'geometry': {'type': 'LineString', 'coordinates': coords},
                  'properties': {'name': p['feature_name'], 'voltage_kv': kv, 'class': cls(kv, p['feature_name']), 'state': p['state'], 'status': p['status'],
                                 'underground': p['feature_subtype'] != 'Overhead', 'attr_source_osm': p['attribute_source'] == 'Open Street Map'}})
fc = {'type': 'FeatureCollection', 'attribution': 'Electricity transmission lines: Geoscience Australia, Electricity Infrastructure (2026), CC BY 4.0', 'features': feats}
s = json.dumps(fc, separators=(',', ':'))
open(f'{B}/data/transmission.geojson', 'w').write(s)
import collections
print('transmission features', len(feats), 'bytes', len(s), collections.Counter(x['properties']['class'] for x in feats))
