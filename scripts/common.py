# Shared helpers for the AU electricity build: registration list, fuel mapping, GA name normalising.
import csv, json, re, collections, os
import openpyxl

FUELS = ['Black coal', 'Brown coal', 'Gas', 'Hydro', 'Wind', 'Solar', 'Battery', 'Rooftop solar', 'Bioenergy', 'Diesel and other']
REGION_STATES = {'NSW1': {'NSW', 'ACT'}, 'QLD1': {'QLD'}, 'VIC1': {'VIC'}, 'SA1': {'SA'}, 'TAS1': {'TAS'}, 'WEM': {'WA'}}

def load_registration(base):
    wb = openpyxl.load_workbook(os.path.join(base, 'raw/reg/nem-reg.xlsx'), read_only=True)
    rows = list(wb['PU and Scheduled Loads'].iter_rows(values_only=True)); h = rows[0]
    reg = {}
    for r in rows[1:]:
        if r[12]: reg[str(r[12]).strip()] = dict(zip(h, r))
    return reg

def load_mmsdm(base):
    """DUDETAILSUMMARY (region, station id, dispatch type) and STATION names, from the Sept 2026 MMSDM archive."""
    import zipfile, io
    def rows(name):
        with zipfile.ZipFile(os.path.join(base, f'raw/mmsdm/{name}.zip')) as z:
            data = z.read(z.namelist()[0]).decode('utf-8', 'replace')
        hdr = None
        for r in csv.reader(io.StringIO(data)):
            if r and r[0] == 'I': hdr = r
            elif r and r[0] == 'D': yield dict(zip(hdr, r))
    dus = {}
    for d in rows('DUDETAILSUMMARY'):
        if d['END_DATE'] >= '2026/09/19' and d['START_DATE'] <= '2026/09/20': dus[d['DUID']] = d
    st = {d['STATIONID']: d for d in rows('STATION')}
    det = {}
    for d in rows('DUDETAIL'):
        if d['EFFECTIVEDATE'] <= '2026/09/20' and (d['DUID'] not in det or d['EFFECTIVEDATE'] >= det[d['DUID']]['EFFECTIVEDATE']): det[d['DUID']] = d
    return dus, st, det

def fuel_of(primary, descriptor, tech=''):
    p = (primary or '').strip().lower(); d = (descriptor or '').strip().lower()
    if p == 'fossil':
        if 'black coal' in d: return 'Black coal'
        if 'brown coal' in d: return 'Brown coal'
        if any(k in d for k in ('gas', 'methane', 'ethane')): return 'Gas'
        return 'Diesel and other'
    if p == 'hydro': return 'Hydro'
    if p == 'wind': return 'Wind'
    if p == 'solar': return 'Solar'
    if 'battery' in p: return 'Battery'
    if 'biomass' in p: return 'Bioenergy'
    return None

STOP = r'\b(power|station|stations|solar|wind|farm|farms|windfarm|park|energy|hub|bess|battery|hydro|hydroelectric|pv|plant|gas|turbine|turbines|facility|project|renewable|the|and|ps|sf|wf|stage|units?|system|storage|green|sun|mt|mount|sugar|mill|hybrid|\d+)\b'
def norm(s):
    s = (s or '').lower().replace("'", '')
    return re.sub(r'\s+', ' ', re.sub(STOP, ' ', re.sub(r'[^a-z0-9 ]', ' ', s))).strip()

def read_csv(path): return list(csv.DictReader(open(path, newline='')))
