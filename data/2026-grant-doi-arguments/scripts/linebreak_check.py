"""Grant ids broken across a line. In GROBID text a line break inside an identifier usually shows up as a space
("10.54499/UIDB/ 50020/2020", "207467/Z/17/ Z"). For the 7 Dec acknowledgement sample (OpenAlex full text):
  1. grant DOIs: how many 'unregistered' DOIs become registered once the text is joined across that space
     (i.e. our own pattern stopped at the break), and how many stay unmatched (typos, never registered);
  2. grant numbers: real grant numbers (not all digits) that only appear split by a space next to a / - or . separator,
     and whether OpenAlex links the paper to that grant, against numbers written in one piece.
Output: results/linebreak_dois.csv, results/linebreak_numbers.csv, data/linebreak_examples.txt"""
import sys, os, re, json, gzip, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FUNDERS, oa
from match import norm, load, NAME_RE, DOI_RE
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [json.loads(l) for l in open(f'{HERE}/data/oa_tei_sample.jsonl')]
rows = [r for r in rows if not r.get('missing') and not r['platform'] and r.get('author_text')]
DASH = re.compile('[‐‑‒–−]')
ex_lines = []

# ---- 1. DOIs ----
def dois_joined(s, text):
    """each grant-DOI mention: (strict string, registered strict?, registered after joining up to 2 following
    space-separated pieces?)"""
    _, reg = load(s); pre = FUNDERS[s]['prefix']; out = []
    text = DASH.sub('-', text)
    for m in re.finditer(re.escape(pre) + r"/[^\s,;\"<>\)\]&]*", text, re.I):
        raw = m.group(0).lower(); d = raw.rstrip('.')
        if d in reg: out.append((d, True, True)); continue
        rest = text[m.end():m.end() + 40]
        pieces = re.findall(r"\s+([^\s,;\"<>\)\]&]+)", rest)[:2]
        # keep a trailing dot while joining ("10.54499/2022." + "00788"); strip it only to test the result
        joined, hit = raw, False
        for p in pieces:
            joined = joined + p.lower()
            if joined.rstrip('.') in reg: hit = True; break
        out.append((d, False, hit))
    return out
dtally = collections.defaultdict(collections.Counter)
for r in rows:
    s = r['funder']
    if s not in FUNDERS or not FUNDERS[s].get('prefix'): continue
    # count each (paper, DOI, outcome) once: nested acknowledgement and funding sections repeat text
    for d, strict, joined in sorted(set(dois_joined(s, r['author_text']))):
        k = 'registered' if strict else ('split_by_line_break' if joined else 'unmatched')
        dtally[s][k] += 1
        if k == 'split_by_line_break' and sum(1 for l in ex_lines if l.startswith(f'doi {s}')) < 3:
            i = r['author_text'].lower().find(d[:14]); ex_lines.append(f"doi {s} {r['work']} {r['author_text'][max(0,i):i+len(d)+20]!r}")
with open(f'{HERE}/results/linebreak_dois.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['funder', 'paper_doi_pairs', 'registered_as_written', 'registered_once_joined_across_break', 'unmatched', 'pct_unmatched_naive', 'pct_unmatched_after_join'])
    for s, c in sorted(dtally.items()):
        n = sum(c.values())
        w.writerow([s, n, c['registered'], c['split_by_line_break'], c['unmatched'],
                    round(100 * (c['split_by_line_break'] + c['unmatched']) / n, 1), round(100 * c['unmatched'] / n, 1)])

# ---- 2. numbers ----
TOKS = re.compile(r'\S+')
def split_numbers(s, text):
    """real grant ids that appear only across a space that sits at a separator or inside a digit run"""
    ids, _ = load(s)
    t = DOI_RE.sub(' ', DASH.sub('-', text))
    toks = [x.strip('()[],;:') for x in TOKS.findall(t)]
    whole = set()
    for x in toks:
        for seg in [x] + re.split(r'[-/.]', x):
            n = norm(seg)
            if n in ids: whole.add(n)
        n = norm(x)
        if n in ids: whole.add(n)
    split = {}
    for i in range(len(toks) - 1):
        a, b = toks[i], toks[i + 1]
        if not a or not b: continue
        brk = a[-1] in '-/.' or b[0] in '-/.'   # a break next to a separator; digit-digit splits were too noisy (page ranges)
        if not brk: continue
        joined = a + b
        # candidate ids: the joined string, and its pieces after the first separator
        cands = {norm(joined)} | {norm(joined[m.start() + 1:]) for m in re.finditer(r'[-/.]', joined)}
        cands |= {norm(joined[:m.start()]) for m in re.finditer(r'[-/.]', joined)}
        for n in cands:
            if n in ids and n not in whole and len(n) >= 5 and not n.isdigit():
                # the id must actually span the break (not fit inside a or b alone)
                if n not in norm(a) and n not in norm(b): split[n] = f'{a} {b}'
    return whole, split
REG = {}
def reg(s):
    if s in REG: return REG[s]
    p = f'{HERE}/data/registry_ids/{s}.json.gz'; bn = collections.defaultdict(set); allids = set()
    for a in (json.load(gzip.open(p, 'rt'))['registry'] if os.path.exists(p) else []):
        gid = a['id'].split('/')[-1]; allids.add(gid)
        for x in [a.get('funder_award_id') or ''] + (a.get('alternate_funder_award_ids') or []):
            if x: bn[norm(x)].add(gid)
    REG[s] = (bn, allids); return REG[s]
cites = []   # (funder, work, id, kind)
RAW = {}
for r in rows:
    s = r['funder']
    if s not in NAME_RE or not NAME_RE[s].search(r['author_text']): continue
    whole, split = split_numbers(s, r['author_text'])
    bn, _ = reg(s)
    for n in whole:
        if bn.get(n): cites.append((s, r['work'], n, 'one_piece'))
    for n, raw in split.items():
        if bn.get(n):
            cites.append((s, r['work'], n, 'split_by_line_break')); RAW[(r['work'], n)] = raw
            if sum(1 for l in ex_lines if l.startswith(f'num {s}')) < 4: ex_lines.append(f"num {s} {r['work']} {raw!r} -> {n}")
works = sorted({c[1] for c in cites})
def awards(w):
    r = oa(f'works/{w}?select=id,awards')
    return {a['id'].split('/')[-1] for a in ((r or {}).get('awards') or [])}
with ThreadPoolExecutor(8) as ex: AW = dict(zip(works, ex.map(awards, works)))
ntally = collections.defaultdict(collections.Counter)
for s, w, n, kind in cites:
    bn, _ = reg(s)
    ntally[(s, kind)]['linked' if AW[w] & bn[n] else 'not_linked'] += 1
    ntally[('ALL', kind)]['linked' if AW[w] & bn[n] else 'not_linked'] += 1
with open(f'{HERE}/results/linebreak_numbers.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['funder', 'written', 'citations', 'linked_to_grant', 'pct_linked'])
    for (s, kind), c in sorted(ntally.items()):
        n = sum(c.values()); w.writerow([s, kind, n, c['linked'], round(100 * c['linked'] / n, 1)])
with open(f'{HERE}/data/linebreak_number_cites.jsonl', 'w') as fh:
    for s, w, n, kind in cites:
        bn, _ = reg(s)
        fh.write(json.dumps(dict(funder=s, work=w, id=n, written=kind, linked=bool(AW[w] & bn[n]), grant_records=sorted(bn[n]), raw=RAW.get((w, n)))) + '\n')
open(f'{HERE}/data/linebreak_examples.txt', 'w').write('\n'.join(ex_lines) + '\n')
print(open(f'{HERE}/results/linebreak_dois.csv').read()); print(open(f'{HERE}/results/linebreak_numbers.csv').read())
print('\n'.join(ex_lines))
