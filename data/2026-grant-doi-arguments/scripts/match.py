"""Shared matching: each funder's set of real grant ids (normalised), its registered grant DOIs, name patterns,
and the functions that find grant DOIs and real grant ids in a piece of text."""
import re, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE
NAMES = {
 'wellcome': r'wellcome', 'eu': r'european (union|commission|research council|research executive)|horizon[ -]?2020|\bh2020\b|horizon europe|\berc\b|marie[ -]?(sk|curie)|\bmsca\b|grant agreement|\bfp7\b',
 'doe': r'department of energy|\bdoe\b|office of science|\bd\.o\.e\.', 'jst': r'japan science and technology|\bjst\b',
 'fct': r'funda[cç][aã]o para a ci[eê]ncia|\bfct\b|portuguese (national )?(foundation|science)', 'fwf': r'\bfwf\b|austrian science fund',
 'nwo': r'\bnwo\b|netherlands organi[sz]ation for scientific research|dutch research council|nederlandse organisatie voor wetenschappelijk',
 'frq': r'fonds de recherche du qu[eé]bec|\bfrq|fonds de la recherche en sant[eé] du qu[eé]bec|\bfrsq\b',
 'anr': r'agence nationale de la recherche|\banr\b|french national research agency|investissements d.avenir',
 'hfsp': r'human frontier|\bhfsp', 'aha': r'american heart association|\baha\b', 'acs': r'american cancer society',
 'dff': r'independent research fund denmark|danmarks frie forskningsfond|\bdff\b|danish (council|research council) for independent research',
 'moore': r'moore foundation|\bgbmf', 'twcf': r'templeton world charity', 'jsmf': r'mcdonnell foundation', 'czi': r'chan zuckerberg|\bczi\b',
 'wwtf': r'\bwwtf\b|vienna science and technology fund|wiener wissenschafts', 'cfi': r'canada foundation for innovation|\bcfi\b|fondation canadienne pour l.innovation'}
NAME_RE = {s: re.compile(p, re.I) for s, p in NAMES.items()}
def norm(s): return re.sub(r'[^A-Z0-9]', '', s.upper())
def ok(n): return len(n) >= 5 and any(c.isdigit() for c in n)
_cache = {}
def load(s):
    if s in _cache: return _cache[s]
    ids = set(); recs = json.load(gzip.open(f'{HERE}/data/doi_records.json.gz', 'rt'))[s]
    raw = list(recs['awards'])
    p = f'{HERE}/data/registry_ids/{s}.json.gz'
    if os.path.exists(p):
        for a in json.load(gzip.open(p, 'rt'))['registry']:
            raw.append(a.get('funder_award_id') or ''); raw += a.get('alternate_funder_award_ids') or []
    for r in raw:
        if not r or len(r) > 40: continue
        n = norm(r)
        if ok(n): ids.add(n)
        if '/' in r:
            f = norm(r.split('/')[0])
            if ok(f): ids.add(f)
    dois = set(recs['dois'])
    _cache[s] = (ids, dois); return _cache[s]
TOK = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9]|[-/.:_‐–](?=[A-Za-z0-9]))*')
SEP = re.compile(r'[-/.:_‐–]')
DOI_RE = re.compile(r'(https?://)?(dx\.)?(doi\.org/)?\b10\.\d{4,9}/[^\s,;"<>\)\]&]+', re.I)
def grant_ids(s, text):
    """real grant ids of funder s written in text as numbers (normalised); DOIs are removed first, so a grant DOI
    does not count as a grant number"""
    ids, _ = load(s); found = set()
    toks = TOK.findall(DOI_RE.sub(' ', text))
    for i, t in enumerate(toks):
        variants = [t]
        if i > 0 and toks[i-1].isalpha() and len(toks[i-1]) <= 4: variants.append(toks[i-1] + t)
        for v in variants:
            segs = SEP.split(v)[:7]
            for a in range(len(segs)):
                for b in range(a + 1, len(segs) + 1):
                    n = norm(''.join(segs[a:b]))
                    if n in ids: found.add(n)
    return found
def grant_dois(s, text):
    """(registered, unregistered) grant DOIs of funder s's prefix found in text"""
    _, dois = load(s); pre = FUNDERS[s]['prefix']
    reg, unreg = set(), set()
    text = re.sub('[\u2010\u2011\u2012\u2013\u2212]', '-', text)
    for m in re.finditer(re.escape(pre) + r"/[^\s,;\"<>\)\]&]+", text, re.I):
        d = m.group(0).lower().rstrip('.')
        (reg if d in dois else unreg).add(d)
    return reg, unreg
def grant_ids_near(s, text, window=300):
    """real grant numbers of funder s within `window` characters of a mention of the funder's name"""
    spans = [(max(0, m.start() - window), m.end() + window) for m in NAME_RE[s].finditer(text)]
    if not spans: return set()
    spans.sort(); merged = [list(spans[0])]
    for a, b in spans[1:]:
        if a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
        else: merged.append([a, b])
    found = set()
    for a, b in merged: found |= grant_ids(s, text[a:b])
    return found
