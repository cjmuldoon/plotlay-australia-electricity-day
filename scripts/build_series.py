# Build data/units.csv, data/series.csv, data/regions.csv and data/interconnector_series.csv for the day.
# Time: NEM market time (AEST, UTC+10), interval END as AEMO stamps it: 288 stops 2026-09-19T00:05 .. 2026-09-20T00:00.
# WEM (AWST, UTC+8) is shifted +2 h; a WEM 5-minute interval starting at AWST t maps to the NEM stop t + 2 h + 5 min.
# Rooftop PV: AEMO ROOFTOP_PV ACTUAL (MEASUREMENT), half-hour ending values repeated onto the six 5-minute stops inside it.
# WA rooftop: AEMO WA Estimated DPV Generation, a 5-minute point estimate; the NEM stop T takes the estimate stamped AWST T - 2 h.
# Usage: python3 -I build_series.py <base dir>
import sys, csv, datetime as dt, collections
B = sys.argv[1]
D = f'{B}/data'
START = dt.datetime(2026, 9, 19, 0, 5)
STOPS = [START + dt.timedelta(minutes=5 * i) for i in range(288)]
def iso(t): return t.strftime('%Y-%m-%dT%H:%M')
def aemo(s): return dt.datetime.strptime(s, '%Y/%m/%d %H:%M:%S')
ROOF_TYPE = 'measurement'

units = list(csv.DictReader(open(f'{D}/work/units_nem.csv'))) + list(csv.DictReader(open(f'{D}/work/units_wem.csv')))
sign = {u['key']: int(u['sign']) for u in units}
series = collections.defaultdict(dict)   # key -> {stop: mw}

for x in csv.DictReader(open(f'{D}/work/scada.csv')):
    if x['duid'] in sign: series[x['duid']][aemo(x['settlementdate'])] = sign[x['duid']] * float(x['mw'])

wem_keys = {u['key'] for u in units if u['region'] == 'WEM'}
for r in csv.DictReader(open(f'{B}/raw/wem/FacilityScada-2026-09.csv')):
    if r['Facility Code'] not in wem_keys: continue
    t = dt.datetime.strptime(r['Dispatch Interval'], '%d/%m/%Y %H:%M:%S') + dt.timedelta(hours=2, minutes=5)
    if START <= t <= STOPS[-1]: series[r['Facility Code']][t] = float(r['Average MWh']) * 12   # MWh in 5 min -> average MW

# Rooftop, NEM regions
CITY = {'NSW1': ('Sydney', -33.8688, 151.2093), 'QLD1': ('Brisbane', -27.4698, 153.0251), 'VIC1': ('Melbourne', -37.8136, 144.9631), 'SA1': ('Adelaide', -34.9285, 138.6007), 'TAS1': ('Hobart', -42.8821, 147.3272), 'WEM': ('Perth', -31.9523, 115.8613)}
roof = {}
for r in csv.DictReader(open(f'{D}/work/rooftop_{ROOF_TYPE}.csv')):
    if r['region'] in CITY: roof[(r['region'], aemo(r['interval_datetime']))] = float(r['power'])
for reg in ('NSW1', 'QLD1', 'VIC1', 'SA1', 'TAS1'):
    k = f'ROOFTOP_{reg}'
    for t in STOPS:
        m = (t.minute + 29) // 30 * 30
        hh = t.replace(minute=0) + dt.timedelta(minutes=m)   # the half-hour ending at or after t
        if (reg, hh) in roof: series[k][t] = roof[(reg, hh)]
    city, la, lo = CITY[reg]
    units.append(dict(key=k, name=f'Rooftop solar, {reg[:-1]} (AEMO estimate)', station=f'Rooftop solar {reg[:-1]}', fuel='Rooftop solar', region=reg, capacity_mw='', lat=la, lng=lo, location_source=f'Placed at {city} (regional total, not a site)', sign=1))
# Rooftop, WA (SWIS)
dpv = {}
for r in csv.DictReader(open(f'{B}/raw/wem/distributed-pv-new-2026.csv')):
    dpv[dt.datetime.strptime(r['Timestamp'], '%d/%m/%Y %H:%M:%S')] = float(r['Estimated DPV Generation(MW)'])
for t in STOPS:
    a = t - dt.timedelta(hours=2)
    if a in dpv: series['ROOFTOP_WEM'][t] = dpv[a]
units.append(dict(key='ROOFTOP_WEM', name='Rooftop solar, WA SWIS (AEMO estimate)', station='Rooftop solar WA', fuel='Rooftop solar', region='WEM', capacity_mw='', lat=CITY['WEM'][1], lng=CITY['WEM'][2], location_source='Placed at Perth (SWIS total, not a site)', sign=1))

# units.csv
cols = ['key', 'name', 'station', 'fuel', 'region', 'capacity_mw', 'lat', 'lng', 'location_source']
with open(f'{D}/units.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols)
    for u in units: w.writerow([u[c] for c in cols])

# series.csv (missing values reported, not filled)
missing = collections.Counter()
with open(f'{D}/series.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'time', 'mw'])
    for u in units:
        s = series.get(u['key'], {})
        for t in STOPS:
            if t in s: w.writerow([u['key'], iso(t), f'{s[t]:.1f}'])
            else: missing[u['key']] += 1
print('series keys', len(units), 'missing values', sum(missing.values()), missing.most_common(8))

# regions.csv: NEM TOTALDEMAND, WEM operational demand
with open(f'{D}/regions.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['region', 'time', 'demand_mw', 'measure'])
    for x in csv.DictReader(open(f'{D}/work/regionsum.csv')):
        w.writerow([x['region'], iso(aemo(x['settlementdate'])), f"{float(x['totaldemand']):.1f}", 'TOTALDEMAND (NEM operational demand, as generated, excludes rooftop PV)'])
    for r in csv.DictReader(open(f'{B}/raw/wem/OperationalDemandWithdrawal-2026.csv')):
        t = dt.datetime.strptime(r['Dispatch Interval'], '%d/%m/%Y %H:%M:%S') + dt.timedelta(hours=2, minutes=5)
        if START <= t <= STOPS[-1]: w.writerow(['WEM', iso(t), f"{float(r['Operational Demand']):.1f}", 'WEM Operational Demand (AEMO WA)'])

# interconnector_series.csv
with open(f'{D}/interconnector_series.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'time', 'mw', 'export_limit', 'import_limit'])
    for x in sorted(csv.DictReader(open(f'{D}/work/interconnector.csv')), key=lambda x: (x['id'], x['settlementdate'])):
        w.writerow([x['id'], iso(aemo(x['settlementdate'])), f"{float(x['mwflow']):.1f}", f"{float(x['exportlimit']):.1f}", f"{float(x['importlimit']):.1f}"])
