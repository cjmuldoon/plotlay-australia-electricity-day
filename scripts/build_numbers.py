# Compute the key facts for numbers.json from data/*.csv (so every number traces to the published files).
# Usage: python3 -I build_numbers.py <base dir>
import sys, csv, json, collections
B = sys.argv[1]; D = f'{B}/data'
units = {u['key']: u for u in csv.DictReader(open(f'{D}/units.csv'))}
S = collections.defaultdict(dict)
for x in csv.DictReader(open(f'{D}/series.csv')): S[x['time']][x['key']] = float(x['mw'])
times = sorted(S)
REN = {'Wind', 'Solar', 'Hydro', 'Bioenergy', 'Battery', 'Rooftop solar'}   # AEMO QED definition (battery = discharge only)
def agg(t, regions):
    by = collections.defaultdict(float); charge = 0.0
    for k, v in S[t].items():
        u = units[k]
        if u['region'] not in regions: continue
        if v >= 0: by[u['fuel']] += v
        elif u['fuel'] == 'Battery': charge += v
        else: by['_load_' + u['fuel']] += v
    gen = sum(v for f, v in by.items() if not f.startswith('_'))
    return by, gen, charge
NEM = {'NSW1', 'QLD1', 'VIC1', 'SA1', 'TAS1'}; ALL = NEM | {'WEM'}
rows = []
for t in times:
    by, gen, ch = agg(t, ALL); nby, ngen, nch = agg(t, NEM); wby, wgen, wch = agg(t, {'WEM'})
    rows.append(dict(t=t, all=gen, all_ex=gen - by['Rooftop solar'], nem=ngen, nem_by=nby, nem_ch=nch, wem=wgen, wem_by=wby, all_by=by, all_ch=ch))
def share(by, gen, fuels): return 100 * sum(by[f] for f in fuels) / gen if gen else 0
mx = max(rows, key=lambda r: r['all']); mn = min(rows, key=lambda r: r['all'])
mxe = max(rows, key=lambda r: r['all_ex']); mne = min(rows, key=lambda r: r['all_ex'])
# AEMO-comparable: NEM, half-hour ending averages
hh = []
for i in range(0, 288, 6):
    blk = rows[i:i + 6]
    by = collections.defaultdict(float)
    for r in blk:
        for f, v in r['nem_by'].items(): by[f] += v / 6
    gen = sum(v for f, v in by.items() if not f.startswith('_'))
    ch = sum(r['nem_ch'] for r in blk) / 6
    hh.append(dict(t=blk[-1]['t'], by=by, gen=gen, ren=share(by, gen, REN), ch=ch))
hmax = max(hh, key=lambda h: h['ren']); hmin = min(hh, key=lambda h: h['ren'])
r5max = max(rows, key=lambda r: share(r['nem_by'], r['nem'], REN))
rall5 = max(rows, key=lambda r: share(r['all_by'], r['all'], REN))
chmin = min(hh, key=lambda h: h['ch']); ch5 = min(rows, key=lambda r: r['nem_ch'])
h1230 = next(h for h in hh if h['t'].endswith('12:30'))
dmax = max(hh, key=lambda h: h['by']['Battery'])
wem_check = []
for r in rows:
    wem_check.append((r['t'], r['wem'] - r['wem_by']['Rooftop solar'] + sum(v for f, v in r['wem_by'].items() if f.startswith('_'))))
# evening peak: highest NEM TOTALDEMAND (sum of regions) between 16:00 and 22:00
dem = collections.defaultdict(float); wdem = {}; sa = {}
for x in csv.DictReader(open(f'{D}/regions.csv')):
    if x['region'] == 'WEM': wdem[x['time']] = float(x['demand_mw'])
    else: dem[x['time']] += float(x['demand_mw'])
    if x['region'] == 'SA1': sa[x['time']] = float(x['demand_mw'])
ev = max((t for t in dem if '16:00' <= t[11:] <= '22:00'), key=lambda t: dem[t])
er = next(r for r in rows if r['t'] == ev)
evhh = max((h for h in hh if '16:30' <= h['t'][11:] <= '22:00'), key=lambda h: h['gen'])
sa_min = min(sa, key=lambda t: sa[t])
# interconnectors vs limits
IC = collections.defaultdict(list)
for x in csv.DictReader(open(f'{D}/interconnector_series.csv')): IC[x['key']].append(x)
icout = {}
for k, xs in IC.items():
    best = None; at_limit = 0
    for x in xs:
        mw, e, i = float(x['mw']), float(x['export_limit']), float(x['import_limit'])
        lim = e if mw >= 0 else i
        head = (lim - mw) if mw >= 0 else (mw - lim)   # MW of headroom left in the direction of flow
        if head <= 1.0 and abs(mw) >= 10: at_limit += 1
        if abs(mw) >= 10 and (best is None or head < best[0]): best = (head, x)
    big = max(xs, key=lambda x: abs(float(x['mw'])))
    icout[k] = {'largest_flow_mw': float(big['mw']), 'largest_flow_time': big['time'], 'largest_flow_limit_in_that_direction_mw': float(big['export_limit'] if float(big['mw']) >= 0 else big['import_limit']),
                'least_headroom_mw': round(best[0], 1), 'least_headroom_time': best[1]['time'], 'least_headroom_flow_mw': float(best[1]['mw']),
                'least_headroom_limit_mw': float(best[1]['export_limit'] if float(best[1]['mw']) >= 0 else best[1]['import_limit']), 'intervals_within_1mw_of_limit': at_limit, 'note': 'Headroom and at-limit counts ignore intervals with flow under 10 MW (a zero limit with zero flow is not congestion)'}
energy = collections.defaultdict(float)
for r in rows:
    for f, v in r['all_by'].items():
        if not f.startswith('_'): energy[f] += v / 12
tot_e = sum(energy.values())
def r1(x): return round(x, 1)
out = {
    'day': '2026-09-19', 'time_convention': 'NEM market time (AEST, UTC+10), interval end; 288 stops 2026-09-19T00:05 to 2026-09-20T00:00; WEM shifted +2 h',
    'total_output_incl_rooftop_gw': {'max': r1(mx['all'] / 1000), 'max_time': mx['t'], 'min': r1(mn['all'] / 1000), 'min_time': mn['t']},
    'total_output_excl_rooftop_gw': {'max': r1(mxe['all_ex'] / 1000), 'max_time': mxe['t'], 'min': r1(mne['all_ex'] / 1000), 'min_time': mne['t']},
    'total_definition': 'Sum of positive output of every unit in series.csv (NEM + WEM). Battery charging and pump loads are not output and are left out of the total. Incl rooftop adds the AEMO rooftop PV estimates (NEM regions + WA SWIS).',
    'energy_gwh_by_fuel_nem_plus_wem': {f: round(v / 1000, 2) for f, v in sorted(energy.items(), key=lambda a: -a[1])},
    'energy_share_by_fuel_pct': {f: r1(100 * v / tot_e) for f, v in sorted(energy.items(), key=lambda a: -a[1])},
    'renewable_definition': "AEMO QED Q3 2026 footnote 31: renewable generation and storage = grid-scale wind and solar, hydro (including pumped hydro), biomass, battery discharge and distributed PV; total generation = large-scale generation + estimated distributed PV. We follow it: Wind + Solar + Hydro + Bioenergy + Battery (discharge only) + Rooftop solar, over all positive output plus rooftop. AEMO computes it half-hourly.",
    'nem_renewable_share_max_half_hour': {'pct': r1(hmax['ren']), 'half_hour_ending': hmax['t'], 'rooftop_pct': r1(100 * hmax['by']['Rooftop solar'] / hmax['gen']), 'grid_solar_pct': r1(100 * hmax['by']['Solar'] / hmax['gen']), 'wind_pct': r1(100 * hmax['by']['Wind'] / hmax['gen']), 'coal_pct': r1(100 * (hmax['by']['Black coal'] + hmax['by']['Brown coal']) / hmax['gen']), 'gas_pct': r1(100 * hmax['by']['Gas'] / hmax['gen'])},
    'nem_renewable_share_min_half_hour': {'pct': r1(hmin['ren']), 'half_hour_ending': hmin['t']},
    'nem_renewable_share_max_5min': {'pct': r1(share(r5max['nem_by'], r5max['nem'], REN)), 'time': r5max['t'], 'note': 'Rooftop values are half-hourly, repeated onto 5-minute stops'},
    'nem_plus_wem_renewable_share_max_5min': {'pct': r1(share(rall5['all_by'], rall5['all'], REN)), 'time': rall5['t']},
    'official_record': {'source': 'AEMO Quarterly Energy Dynamics Q3 2026, section 2.4.3', 'pct': 80.4, 'half_hour_ending': '2026-09-19T12:30', 'rooftop_pct': 51.8, 'grid_solar_pct': 16.4, 'wind_pct': 11.2},
    'battery_charging_nem': {'max_half_hour_mw': r1(-chmin['ch']), 'half_hour_ending': chmin['t'], 'max_5min_mw': r1(-ch5['nem_ch']), 'time_5min': ch5['t'], 'half_hour_ending_1230_mw': r1(-h1230['ch']), 'max_half_hour_discharge_mw': r1(dmax['by']['Battery']), 'max_half_hour_discharge_ending': dmax['t'], 'official_discharge_record': 'AEMO QED Q3 2026: peak battery discharge record 4,616 MW, half-hour ending 18:30 on 23 August 2026 (not this day)', 'official': 'AEMO QED Q3 2026: peak battery charging 4,414 MW, half-hour ending 12:30 on 19 September 2026 (record)'},
    'evening_peak': {'time': ev, 'definition': 'Highest NEM TOTALDEMAND (sum of five regions) between 16:00 and 22:00',
                     'nem_totaldemand_mw': r1(dem[ev]), 'nem_output_incl_rooftop_mw': r1(er['nem']),
                     'coal_share_pct': r1(share(er['nem_by'], er['nem'], ['Black coal', 'Brown coal'])), 'gas_share_pct': r1(share(er['nem_by'], er['nem'], ['Gas'])),
                     'hydro_share_pct': r1(share(er['nem_by'], er['nem'], ['Hydro'])), 'wind_share_pct': r1(share(er['nem_by'], er['nem'], ['Wind'])), 'battery_discharge_share_pct': r1(share(er['nem_by'], er['nem'], ['Battery'])),
                     'renewable_share_pct': r1(share(er['nem_by'], er['nem'], REN)), 'battery_discharge_mw': r1(er['nem_by']['Battery'])},
    'midday_vs_evening_coal_mw': {'at_record_half_hour': r1(hmax['by']['Black coal'] + hmax['by']['Brown coal']), 'at_evening_peak': r1(er['nem_by']['Black coal'] + er['nem_by']['Brown coal'])},
    'sa_totaldemand_min': {'mw': sa[sa_min], 'time': sa_min, 'official': 'AEMO QED Q3 2026: South Australia new Q3 minimum operational demand of -38 MW, half-hour ending 13:30 on Saturday 19 September (half-hourly operational demand, a slightly different measure from 5-minute TOTALDEMAND)'},
    'wem': {'max_output_incl_rooftop_mw': r1(max(r['wem'] for r in rows)), 'renewable_share_max_5min_pct': r1(max(share(r['wem_by'], r['wem'], REN) for r in rows)),
            'operational_demand_min_mw': min(wdem.values()), 'operational_demand_max_mw': max(wdem.values())},
    'interconnectors': icout,
}
json.dump(out, open(f'{D}/numbers.json', 'w'), indent=2)
print(json.dumps(out, indent=1)[:6000])
