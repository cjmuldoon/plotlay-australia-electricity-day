# WEM (SWIS, Western Australia) units: fuel and location for each facility with non-zero SCADA on the day.
# AEMO WA publishes no fuel type, so fuel is set here by hand from the facility name and owner.
# Location: GA Major Power Stations by exact feature_name, else OSM power=plant name (ODbL), else GA substation (approximate).
# Usage: python3 -I build_units_wem.py <base dir>  -> data/work/units_wem.csv
import sys, csv, json, collections, datetime as dt
B = sys.argv[1]
# code: (plain name, fuel, ('GA'|'OSM'|'SUB', name) or None)
WEM = {
    'NEWGEN_KWINANA_CCG1': ('NewGen Kwinana', 'Gas', ('GA', 'Kwinana Newgen')),
    'BW1_BLUEWATERS_G2': ('Bluewaters unit 2', 'Black coal', ('GA', 'Collie (Bluewaters)')),
    'BW2_BLUEWATERS_G1': ('Bluewaters unit 1', 'Black coal', ('GA', 'Collie (Bluewaters)')),
    'COLLIE_G1': ('Collie Power Station', 'Black coal', ('GA', 'Collie A')),
    'MUJA_G7': ('Muja unit 7', 'Black coal', ('GA', 'Muja D')), 'MUJA_G8': ('Muja unit 8', 'Black coal', ('GA', 'Muja D')),
    'YANDIN_WF1': ('Yandin Wind Farm', 'Wind', ('GA', 'Yandin Wind Farm')),
    'WARRADARGE_WF1': ('Warradarge Wind Farm', 'Wind', ('GA', 'Warradarge Wind Farm')),
    'ALINTA_PNJ_U1': ('Alinta Pinjarra unit 1', 'Gas', ('GA', 'Pinjarra Bauxite Mine And Alumina Refinery')),
    'ALINTA_PNJ_U2': ('Alinta Pinjarra unit 2', 'Gas', ('GA', 'Pinjarra Bauxite Mine And Alumina Refinery')),
    'INVESTEC_COLLGAR_WF1': ('Collgar Wind Farm', 'Wind', ('GA', 'Collgar Wind Farm')),
    'BADGINGARRA_WF1': ('Badgingarra Wind Farm', 'Wind', ('OSM', 'Badgingarra Wind Farm')),
    'FLATROCKS_WF1': ('Flat Rocks Wind Farm', 'Wind', ('SUB', 'Kojonup')),
    'KWINANA_GT2': ('Kwinana gas turbine 2', 'Gas', ('GA', 'Kwinana High Efficiency Gas Turbine Plant')),
    'KWINANA_GT3': ('Kwinana gas turbine 3', 'Gas', ('GA', 'Kwinana High Efficiency Gas Turbine Plant')),
    'EDWFMAN_WF1': ('Emu Downs Wind Farm', 'Wind', ('GA', 'Emu Downs Wind Farm')),
    'PHOENIX_KWINANA_WTE_G1': ('Kwinana Waste to Energy', 'Bioenergy', ('OSM', 'Kwinana Waste to Energy Plant')),
    'ALINTA_WGP_GT': ('Alinta Wagerup gas turbine', 'Gas', ('GA', 'Wagerup')),
    'ALINTA_WGP_U2': ('Alinta Wagerup unit 2', 'Gas', ('GA', 'Wagerup')),
    'ALINTA_WGP_ESR1': ('Alinta Wagerup battery', 'Battery', ('GA', 'Wagerup')),
    'TIWEST_COG1': ('Tronox Kwinana cogeneration', 'Gas', ('GA', 'Kwinana')),
    'COLLIE_ESR4': ('Synergy Collie battery 4', 'Battery', ('GA', 'Collie A')),
    'COLLIE_ESR5': ('Synergy Collie battery 5', 'Battery', ('GA', 'Collie A')),
    'COLLIE_ESR1': ('Neoen Collie Battery 1', 'Battery', ('OSM', 'Collie Battery')),
    'COLLIE_BESS2': ('Neoen Collie Battery 2', 'Battery', ('OSM', 'Collie Battery')),
    'KWINANA_ESR1': ('Synergy Kwinana battery 1', 'Battery', ('OSM', 'Kwinana BESS 1')),
    'KWINANA_ESR2': ('Synergy Kwinana battery 2', 'Battery', ('OSM', 'Kwinana BESS 2')),
    'SBSOLAR1_CUNDERDIN_PV1': ('Cunderdin Solar Farm', 'Solar', ('OSM', 'Cunderdin Solar Farm')),
    'STHRNCRS_EG': ('Southern Cross Energy (Goldfields)', 'Gas', ('GA', 'Kambalda')),
    'MERSOLAR_PV1': ('Merredin Solar Farm', 'Solar', ('GA', 'Merredin Solar Farm')),
    'ALINTA_WWF': ('Walkaway Wind Farm', 'Wind', ('GA', 'Walkaway Wind Farm')),
    'PERTHENERGY_KWINANA_GT1': ('Kwinana Swift gas turbine', 'Gas', ('GA', 'Kwinana Swift')),
    'MWF_MUMBIDA_WF1': ('Mumbida Wind Farm', 'Wind', ('GA', 'Mumbida Wind Farm')),
    'GREENOUGH_RIVER_PV1': ('Greenough River Solar Farm', 'Solar', ('GA', 'Greenough River Solar Farm')),
    'ALBANY_WF1': ('Albany Wind Farm', 'Wind', ('GA', 'Albany Wind Farm')),
    'GRASMERE_WF1': ('Grasmere Wind Farm', 'Wind', ('GA', 'Grasmere Wind Farm (Albany Stage Ii)')),
    'TAMALA_PARK': ('Tamala Park landfill gas', 'Bioenergy', None),
    'RED_HILL': ('Red Hill landfill gas', 'Bioenergy', None),
    'SOUTH_CARDUP': ('South Cardup landfill gas', 'Bioenergy', None),
    'HENDERSON_RENEWABLE_IG1': ('Henderson landfill gas', 'Bioenergy', None),
    'BIOGAS01': ('Biogas 01', 'Bioenergy', None),
    'NORTHAM_SF_PV1': ('Northam Solar Farm', 'Solar', ('OSM', 'Northam Solar Farm')),
    'SKYFRM_MTBARKER_WF1': ('Mt Barker Wind Farm', 'Wind', ('SUB', 'Mount Barker')),
    'NEWGEN_NEERABUP_GT1': ('NewGen Neerabup', 'Gas', ('GA', 'Neerabup')),
    'BLAIRFOX_WESTHILLS_WF3': ('West Hills Wind Farm', 'Wind', ('OSM', 'Sumich West Hills Wind Farm')),
    'BLAIRFOX_KARAKIN_WF1': ('Karakin Wind Farm', 'Wind', None),
    'BLAIRFOX_BEROSRD_WF1': ('Beros Road Wind Farm', 'Wind', None),
    'DCWL_DENMARK_WF1': ('Denmark Community Wind Farm', 'Wind', ('OSM', 'Denmark Community Windfarm')),
    'MUNGARRA_GT1': ('Mungarra gas turbine 1', 'Gas', ('GA', 'Mungarra')), 'MUNGARRA_GT3': ('Mungarra gas turbine 3', 'Gas', ('GA', 'Mungarra')),
    'WEST_KALGOORLIE_GT2': ('West Kalgoorlie gas turbine 2', 'Gas', ('GA', 'West Kalgoorlie')),
    'WEST_KALGOORLIE_GT3': ('West Kalgoorlie gas turbine 3', 'Gas', ('GA', 'West Kalgoorlie')),
    'BREMER_BAY_WF1': ('Bremer Bay Wind Farm', 'Wind', None),
    'AMBRISOLAR_PV1': ('Ambri solar', 'Solar', None),
    'KALBARRI_WF1': ('Kalbarri Wind Farm', 'Wind', ('OSM', 'Kalbarri Wind Farm')),
    'TESLA_GERALDTON_G1': ('Tesla Geraldton', 'Diesel and other', ('SUB', 'Geraldton')),
    'TESLA_KEMERTON_G1': ('Tesla Kemerton', 'Diesel and other', ('GA', 'Kemerton')),
    'TESLA_NORTHAM_G1': ('Tesla Northam', 'Diesel and other', None),
    'TESLA_PICTON_G1': ('Tesla Picton', 'Diesel and other', None),
    'KEMERTON_GT11': ('Kemerton gas turbine 11', 'Gas', ('GA', 'Kemerton')), 'KEMERTON_GT12': ('Kemerton gas turbine 12', 'Gas', ('GA', 'Kemerton')),
    'PINJAR_GT1': ('Pinjar gas turbine 1', 'Gas', ('GA', 'Pinjar')), 'PINJAR_GT2': ('Pinjar gas turbine 2', 'Gas', ('GA', 'Pinjar')),
    'PINJAR_GT9': ('Pinjar gas turbine 9', 'Gas', ('GA', 'Pinjar')), 'PINJAR_GT10': ('Pinjar gas turbine 10', 'Gas', ('GA', 'Pinjar')),
    'PINJAR_GT11': ('Pinjar gas turbine 11', 'Gas', ('GA', 'Pinjar')),
    'PRK_AG': ('Parkeston', 'Gas', ('GA', 'Kalgoorlie (Parkeston)')),
}
fac = {r['Facility Code']: r for r in csv.DictReader(open(f'{B}/raw/wem/facilities.csv'))}
ga = {}
for f in json.load(open(f'{B}/raw/ga/power_stations.geojson'))['features']:
    p = f['properties']
    if p['state'] == 'WA': ga.setdefault(p['feature_name'], p)
subs = {}
for f in json.load(open(f'{B}/raw/ga/substations.geojson'))['features']:
    p = f['properties']
    if p['state'] == 'WA': subs.setdefault(p['feature_name'], p)
osm = {}
for el in json.load(open(f'{B}/raw/osm/plants.json'))['elements']:
    t = el.get('tags', {}); c = el.get('center') or el
    if t.get('name') and 'lat' in c and c['lon'] < 129: osm.setdefault(t['name'], (c['lat'], c['lon'], f"{el['type']}/{el['id']}"))
# energy over the NEM day window: AWST interval starts 18 Sep 22:00 to 19 Sep 21:55
t0, t1 = dt.datetime(2026, 9, 18, 22, 0), dt.datetime(2026, 9, 19, 21, 55)
eabs = collections.defaultdict(float); epos = collections.defaultdict(float)
for r in csv.DictReader(open(f'{B}/raw/wem/FacilityScada-2026-09.csv')):
    t = dt.datetime.strptime(r['Dispatch Interval'], '%d/%m/%Y %H:%M:%S')
    if t0 <= t <= t1:
        v = float(r['Average MWh']); eabs[r['Facility Code']] += abs(v); epos[r['Facility Code']] += max(v, 0)
out = []
for code in sorted(eabs, key=lambda c: -eabs[c]):
    if eabs[code] <= 0: continue
    if code not in WEM: print('NO MAPPING', code, eabs[code]); continue
    name, fuel, loc = WEM[code]
    lat = lng = ''; src = 'unplaced'
    if loc:
        kind, n = loc
        if kind == 'GA' and n in ga: lat, lng, src = ga[n]['latitude'], ga[n]['longitude'], f'GA Major Power Stations: {n} (manual match)'
        elif kind == 'OSM' and n in osm: lat, lng, src = osm[n][0], osm[n][1], f'OpenStreetMap (ODbL): {n} {osm[n][2]}'
        elif kind == 'SUB' and n in subs: lat, lng, src = subs[n]['latitude'], subs[n]['longitude'], f'GA Substations: {n} (nearest named substation, approximate)'
        else: print('LOOKUP FAILED', code, loc)
    cap = fac.get(code, {}).get('System Size (MW)') or ''
    out.append(dict(key=code, name=name, station=name, fuel=fuel, region='WEM', capacity_mw=cap, lat=round(lat, 5) if lat != '' else '', lng=round(lng, 5) if lng != '' else '', location_source=src, sign=1, energy_mwh_abs=round(eabs[code], 1), energy_mwh_gen=round(epos[code], 1)))
with open(f'{B}/data/work/units_wem.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(out[0].keys())); w.writeheader(); w.writerows(out)
un = [r for r in out if r['location_source'] == 'unplaced']
print('wem units', len(out), 'unplaced', len(un), 'unplaced MWh', round(sum(r['energy_mwh_abs'] for r in un), 1), 'of', round(sum(r['energy_mwh_abs'] for r in out), 1))
