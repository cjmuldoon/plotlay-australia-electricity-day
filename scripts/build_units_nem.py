# Build the NEM part of units.csv: every DUID with non-zero SCADA on the day, its fuel, region, capacity and location.
# Location order: GA Major Power Stations (CC BY 4.0) by name or manual table, then OpenStreetMap power=plant (ODbL) by name.
# Usage: python3 -I build_units_nem.py <base dir>   -> data/work/units_nem.csv and a report of unplaced units
import sys, json, collections, math, csv
sys.path.insert(0, sys.argv[1] + '/scripts')
from common import *
import locations_manual as LM
B = sys.argv[1]
reg = load_registration(B); dus, st, det = load_mmsdm(B)
scada = read_csv(f'{B}/data/work/scada.csv')
eabs = collections.defaultdict(float); epos = collections.defaultdict(float)
for x in scada:
    v = float(x['mw']); eabs[x['duid']] += abs(v) / 12; epos[x['duid']] += max(v, 0) / 12

ga = [f['properties'] for f in json.load(open(f'{B}/raw/ga/power_stations.geojson'))['features']]
ga_by_name = collections.defaultdict(list)
for g in ga: ga_by_name[g['feature_name']].append(g)
GA_FUEL = {'Fossil': {'Black coal', 'Brown coal', 'Gas', 'Diesel and other'}, 'Wind': {'Wind'}, 'Solar': {'Solar'}, 'Water': {'Hydro'}, 'Biomass Or Waste': {'Bioenergy'}, 'Wind/solar': {'Wind', 'Solar'}}
subs = [f['properties'] for f in json.load(open(f'{B}/raw/ga/substations.geojson'))['features']]
osm = []
for el in json.load(open(f'{B}/raw/osm/plants.json'))['elements']:
    t = el.get('tags', {}); c = el.get('center') or el
    if t.get('name') and 'lat' in c: osm.append({'name': t['name'], 'lat': c['lat'], 'lon': c['lon'], 'source': t.get('plant:source', ''), 'id': f"{el['type']}/{el['id']}"})
BOX = {'NSW1': (-37.6, -28.0, 140.9, 153.7), 'QLD1': (-29.3, -10.0, 137.9, 153.6), 'VIC1': (-39.2, -33.9, 140.9, 150.0), 'SA1': (-38.1, -25.9, 129.0, 141.1), 'TAS1': (-43.7, -39.4, 143.5, 148.6)}
def inbox(r, lat, lon):
    b = BOX.get(r); return b and b[0] <= lat <= b[1] and b[2] <= lon <= b[3]

def ga_auto(name, region, fuel):
    k = set(norm(name).split())
    if not k: return None
    best = []
    for g in ga:
        if g['state'] not in REGION_STATES[region]: continue
        gk = set(norm(g['feature_name']).split())
        if not gk: continue
        okfuel = fuel in GA_FUEL.get(g['primary_fuel_type'], set())
        if gk == k and (okfuel or fuel == 'Battery'): best.append((3 + okfuel, g))
        elif (gk <= k or k <= gk) and okfuel: best.append((2, g))
    best.sort(key=lambda a: -a[0])
    return best[0][1] if best else None

def osm_auto(name, region, fuel):
    k = set(norm(name).split())
    if not k: return None
    want = {'Solar': {'solar'}, 'Wind': {'wind'}, 'Battery': {'battery'}, 'Hydro': {'hydro'}, 'Gas': {'gas'}, 'Black coal': {'coal'}, 'Brown coal': {'coal'}, 'Bioenergy': {'biogas', 'biomass', 'biofuel'}, 'Diesel and other': {'diesel', 'oil'}}.get(fuel, set())
    best = []
    for o in osm:
        if not inbox(region, o['lat'], o['lon']): continue
        ok = set(norm(o['name']).split())
        if not ok: continue
        fuelok = o['source'] in want or not o['source']
        if ok == k: best.append((3 + fuelok, o))
        elif (ok <= k or k <= ok) and fuelok: best.append((2, o))
    best.sort(key=lambda a: -a[0])
    return best[0][1] if best else None

out, unplaced = [], []
station_count = collections.Counter((reg.get(d) or {}).get('Station Name') for d in eabs)
for d in sorted(eabs, key=lambda d: -eabs[d]):
    if eabs[d] <= 0: continue
    r = reg.get(d); ds = dus.get(d, {})
    region = (r or {}).get('Region') or ds.get('REGIONID')
    station = ((r or {}).get('Station Name') or st.get(ds.get('STATIONID'), {}).get('STATIONNAME') or d).strip()
    fuel = fuel_of(r.get('Fuel Source - Primary'), r.get('Fuel Source - Descriptor')) if r else None
    dtype = (r or {}).get('Dispatch Type') or ds.get('DISPATCHTYPE', '')
    if fuel is None:
        fuel = {'PORTWF': 'Wind', 'PIONEER': 'Bioenergy'}.get(d) or ('Hydro' if 'pump' in station.lower() or 'wivenhoe' in station.lower() or d.startswith('KIDSPH') else None)
    if fuel is None: print('NO FUEL', d, station); continue
    cap = None
    if r:
        for c in ('Reg Cap generation (MW)', 'Max Cap generation (MW)', 'Reg Cap consumption (MW)'):
            try: cap = float(str(r.get(c)).replace(',', '')); break
            except (TypeError, ValueError): pass
    if cap is None and d in det:
        try: cap = float(det[d]['REGISTEREDCAPACITY'])
        except ValueError: pass
    sign = -1 if str(dtype).strip().upper() == 'LOAD' else 1
    loc = None
    if d in LM.GA:
        if LM.GA[d]:
            g = ga_by_name[LM.GA[d]][0]; loc = (g['latitude'], g['longitude'], f"GA Major Power Stations: {g['feature_name']} (manual match)")
    else:
        g = ga_auto(station, region, fuel)
        if g: loc = (g['latitude'], g['longitude'], f"GA Major Power Stations: {g['feature_name']}")
    if loc is None:
        o = None
        if d in LM.OSM:
            o = next((x for x in osm if x['name'] == LM.OSM[d]), None) if LM.OSM[d] else None
        else: o = osm_auto(station, region, fuel)
        if o: loc = (o['lat'], o['lon'], f"OpenStreetMap (ODbL): {o['name']} {o['id']}")
    if loc is None and d in LM.SUB:
        sn, ss = LM.SUB[d]
        s_ = next((f for f in subs if f['feature_name'] == sn and f['state'] == ss), None)
        if s_: loc = (s_['latitude'], s_['longitude'], f"GA Substations: {sn} (connection substation, approximate)")
        else: print('MISSING SUB', d, sn)
    name = station if station_count[station] <= 1 else f'{station}, unit {d}'
    row = dict(key=d, name=name, station=station, fuel=fuel, region=region, capacity_mw=cap if cap is not None else '', lat=round(loc[0], 5) if loc else '', lng=round(loc[1], 5) if loc else '', location_source=loc[2] if loc else 'unplaced', sign=sign, energy_mwh_abs=round(eabs[d], 1), energy_mwh_gen=round(epos[d] if sign > 0 else 0, 1))
    out.append(row)
    if not loc: unplaced.append(row)
cols = list(out[0].keys())
with open(f'{B}/data/work/units_nem.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(out)
tot = sum(r['energy_mwh_abs'] for r in out); un = sum(r['energy_mwh_abs'] for r in unplaced)
print('units', len(out), 'unplaced', len(unplaced), 'placed share (abs energy)', round(1 - un / tot, 4))
print(collections.Counter(r['location_source'].split(':')[0] for r in out))
for r in unplaced[:60]: print('U', r['key'], '|', r['station'], r['region'], r['fuel'], r['energy_mwh_abs'])
