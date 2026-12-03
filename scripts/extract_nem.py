# Extract the NEM tables for one market day from the NEMWeb daily archive zips (nested zips of AEMO CSV).
# Usage: python3 -I extract_nem.py <raw/nem dir> <YYYYMMDD> <out dir>
# Writes long CSVs to <out dir>/work/: scada.csv, regionsum.csv, interconnector.csv, rooftop_<type>.csv
import csv, io, os, sys, zipfile

raw, day, out = sys.argv[1], sys.argv[2], sys.argv[3]
work = os.path.join(out, 'work'); os.makedirs(work, exist_ok=True)

def aemo_rows(data):
    """Yield (table, dict) for each D row of an AEMO CSV, using the latest I row as header."""
    hdr = {}
    for row in csv.reader(io.StringIO(data.decode('utf-8', 'replace'))):
        if not row: continue
        if row[0] == 'I': hdr[(row[1], row[2])] = row
        elif row[0] == 'D':
            h = hdr.get((row[1], row[2]))
            if h: yield row[1] + '.' + row[2], dict(zip(h, row))

def inner(path):
    with zipfile.ZipFile(path) as z:
        for n in sorted(z.namelist()):
            b = z.read(n)
            if n.lower().endswith('.zip'):
                with zipfile.ZipFile(io.BytesIO(b)) as z2:
                    for m in z2.namelist(): yield m, z2.read(m)
            else: yield n, b

def w(name, cols, rows):
    with open(os.path.join(work, name), 'w', newline='') as f:
        c = csv.writer(f); c.writerow(cols); c.writerows(rows)
    print(name, len(rows))

# SCADA
rows = []
for n, b in inner(os.path.join(raw, f'PUBLIC_DISPATCHSCADA_{day}.zip')):
    for t, d in aemo_rows(b):
        if t == 'DISPATCH.UNIT_SCADA': rows.append((d['SETTLEMENTDATE'], d['DUID'], d['SCADAVALUE']))
w('scada.csv', ['settlementdate', 'duid', 'mw'], rows)

# DispatchIS: region summary and interconnectors (INTERVENTION = 0 only, the physical run)
rs, ic, tabs = [], [], set()
for n, b in inner(os.path.join(raw, f'PUBLIC_DISPATCHIS_{day}.zip')):
    for t, d in aemo_rows(b):
        tabs.add(t)
        if d.get('INTERVENTION', '0') != '0': continue
        if t == 'DISPATCH.REGIONSUM':
            rs.append((d['SETTLEMENTDATE'], d['REGIONID'], d['TOTALDEMAND'], d.get('DISPATCHABLEGENERATION', ''), d.get('NETINTERCHANGE', ''), d.get('SS_SOLAR_CLEAREDMW', ''), d.get('SS_WIND_CLEAREDMW', '')))
        elif t == 'DISPATCH.INTERCONNECTORRES':
            ic.append((d['SETTLEMENTDATE'], d['INTERCONNECTORID'], d['MWFLOW'], d['EXPORTLIMIT'], d['IMPORTLIMIT'], d.get('MWLOSSES', ''), d.get('MARGINALVALUE', '')))
w('regionsum.csv', ['settlementdate', 'region', 'totaldemand', 'dispatchablegeneration', 'netinterchange', 'ss_solar', 'ss_wind'], rs)
w('interconnector.csv', ['settlementdate', 'id', 'mwflow', 'exportlimit', 'importlimit', 'mwlosses', 'marginalvalue'], ic)
print('DispatchIS tables:', sorted(tabs))

# Rooftop PV actual (weekly zips; keep every row, filter later)
for typ in ('MEASUREMENT', 'SATELLITE'):
    rows = []
    for f in sorted(os.listdir(raw)):
        if f.startswith(f'PUBLIC_ROOFTOP_PV_ACTUAL_{typ}_') and f.endswith('.zip'):
            for n, b in inner(os.path.join(raw, f)):
                for t, d in aemo_rows(b):
                    rows.append((d['INTERVAL_DATETIME'], d['REGIONID'], d['POWER'], d.get('QI', ''), d.get('TYPE', ''), d.get('LASTCHANGED', '')))
    w(f'rooftop_{typ.lower()}.csv', ['interval_datetime', 'region', 'power', 'qi', 'type', 'lastchanged'], rows)
