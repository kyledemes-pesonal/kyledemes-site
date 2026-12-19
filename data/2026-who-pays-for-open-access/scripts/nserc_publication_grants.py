"""NSERC Scientific Publication Grants by fiscal year, from NSERC's open awards data
(https://open.canada.ca/data/en/dataset/c1b0f627-8c29-427c-ab73-33968ad9176e). Download the yearly CSVs you want
(e.g. FY1991.csv to FY2025.csv) into data/nserc/ first. Counts every award whose program name contains "publication",
"journal" or "revue", and writes only yearly counts and totals (the files name individual award holders; nothing
from those columns is kept).
Output: nserc_publication_grants.json   Run: python3 nserc_publication_grants.py   (no API calls)"""
import csv, glob, io, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
out = {}
for f in sorted(glob.glob(os.path.join(HERE, 'data', 'nserc', 'FY*.csv'))):
    raw = open(f, 'rb').read()
    try:
        txt = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        txt = raw.decode('latin1')
    rows = list(csv.DictReader(io.StringIO(txt)))
    prog = [k for k in rows[0] if k.startswith('ProgramNa')][0]  # spelled ProgramNameEN or ProgramNaneEN by year
    sel = [r for r in rows if re.search(r'publication|journal|revue', r[prog], re.I)]
    progs = {}
    for r in sel:
        p = progs.setdefault(r[prog].strip(), {'n': 0, 'amount_cad': 0})
        p['n'] += 1; p['amount_cad'] += int(float(r['AwardAmount'] or 0))
    out[os.path.basename(f)[:-4]] = {'awards_in_file': len(rows), 'programs': progs}
json.dump(out, open(os.path.join(HERE, 'nserc_publication_grants.json'), 'w'), indent=1)
for fy, v in out.items():
    print(fy, v['awards_in_file'], v['programs'] or 'none')
