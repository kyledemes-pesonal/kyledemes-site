"""All from OpenAlex. For each focus funder and selected years: a random sample (seed 42) of the funder's articles and
reviews that OpenAlex holds GROBID full text for; the TEI from the OpenAlex content API; then, in the paper's
acknowledgement/funding text, the funder's grant DOIs and its real grant numbers (near the funder's name)."""
import sys, os, re, json, threading, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE, oa, get, KEY
import match
from concurrent.futures import ThreadPoolExecutor
YEARS = [int(y) for y in os.environ.get('YEARS', '2014,2017,2020,2022,2023,2024,2025,2026').split(',')]
SKIP = {'cfi', 'czi', 'dff'}            # registry ids don't match how papers write grant numbers
N = int(os.environ.get('N', 100)); FLOOR = float(os.environ.get('FLOOR_USD', 30))
PLATFORMS = {'S4210218052', 'S4210238080', 'S4210186582', 'S4210224510', 'S4210239046'}
OUT = os.environ.get('OUT') or f'{HERE}/data/oa_tei_sample.jsonl'
done = set()
if os.path.exists(OUT):
    for l in open(OUT): d = json.loads(l); done.add(d['work'])
lock = threading.Lock()
def strip(x): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x)).strip()
def divs(t, cond):
    """whole <div> elements (nested divs balanced) whose opening tag or first <head> matches cond"""
    out = []
    for m in re.finditer(r'<div\b[^>]*>', t):
        start = m.start(); depth = 0
        for n in re.finditer(r'<div\b[^>]*>|</div>', t[start:]):
            depth += 1 if n.group(0).startswith('<div') else -1
            if depth == 0:
                block = t[start:start + n.end()]; break
        else: continue
        head = re.search(r'<head\b[^>]*>(.*?)</head>', block[:600], re.S)
        if cond(m.group(0), strip(head.group(1)) if head else ''): out.append(block)
    return out
FUND_HEAD = re.compile(r'acknowledg|funding|financial (support|disclosure)|grant|sources? of (funding|support)', re.I)
def author_parts(t):
    back = t[t.find('<back'):] if '<back' in t else ''
    parts = divs(t, lambda tag, head: 'type="acknowledgement"' in tag or 'type="funding"' in tag or bool(FUND_HEAD.search(head)))
    parts += [n for n in re.findall(r'<note\b[^>]*place="(?:foot|headnote)"[^>]*>.*?</note>', t, re.S) if re.search(r'\b(fund|grant|supported by)', n, re.I)]
    seen, uniq = set(), []
    for p in parts:
        if p not in seen: seen.add(p); uniq.append(p)
    return uniq
def analyse(s, t):
    parts = author_parts(t); x = '\n'.join(parts); txt = strip(x)
    rd, ud = match.grant_dois(s, x + ' ' + txt)
    refs = '\n'.join(re.findall(r'<listBibl\b.*?</listBibl>', t, re.S))
    return dict(has_author_section=bool(txt), names_funder=bool(match.NAME_RE[s].search(txt)),
                doi_reg=sorted(rd), doi_unreg=sorted(ud), ids_near=sorted(match.grant_ids_near(s, txt)),
                ids_any=sorted(match.grant_ids(s, txt)), any_doi=sorted(set().union(*match.grant_dois(s, t))),
                ref_doi=sorted(set().union(*match.grant_dois(s, refs))), author_text=txt[:20000])
def budget_left():
    r = oa('rate-limit'); return r['rate_limit']['daily_remaining_usd'] if r else 0
def fetch(w):
    b = get(f"https://content.openalex.org/works/{w}.grobid-xml", headers={'Authorization': 'Bearer ' + KEY, 'User-Agent': 'grant-doi-study/0.1'})
    return b.decode('utf8', 'replace') if b else None
def run(fy):
    s, y = fy; f = FUNDERS[s]
    flt = f"funders.id:{'|'.join(f['oa'])},publication_year:{y},type:article|review,has_content.grobid_xml:true"
    total = oa('works?' + urllib.parse.urlencode({'filter': flt, 'per_page': 1, 'select': 'id'}, safe=':,|'))['meta']['count']
    r = oa('works?' + urllib.parse.urlencode({'filter': flt, 'sample': N, 'seed': 42, 'per_page': N, 'select': 'id,doi,primary_location'}, safe=':,|'))
    works = [w for w in r['results'] if w['id'].split('/')[-1] not in done]
    if works and budget_left() < FLOOR + 0.01 * len(works):
        print('STOP budget', s, y, flush=True); return
    def one(w):
        wid = w['id'].split('/')[-1]; t = fetch(wid)
        src = ((w.get('primary_location') or {}).get('source') or {})
        row = dict(funder=s, year=y, total_with_grobid=total, work=wid, doi=w.get('doi'),
                   source=src.get('display_name'), source_id=(src.get('id') or '').split('/')[-1])
        row['platform'] = row['source_id'] in PLATFORMS
        if not t: row['missing'] = True
        else: row.update(analyse(s, t))
        return row
    with ThreadPoolExecutor(8) as ex: rows = list(ex.map(one, works))
    with lock:
        with open(OUT, 'a') as fh:
            for row in rows: fh.write(json.dumps(row) + '\n')
    ok = [x for x in rows if not x.get('missing')]
    print(s, y, 'total', total, 'got', len(ok), 'ack', sum(x['has_author_section'] for x in ok), 'doi', sum(bool(x['doi_reg'] or x['doi_unreg']) for x in ok),
          'num', sum(bool(x['ids_near']) for x in ok), flush=True)
ONLY = os.environ.get('ONLY')
jobs = [(s, y) for s in FUNDERS if s not in SKIP and (not ONLY or s in ONLY.split(',')) for y in YEARS]
for s in {j[0] for j in jobs}: match.load(s)
with ThreadPoolExecutor(2) as ex: list(ex.map(run, jobs))
print('DONE')
