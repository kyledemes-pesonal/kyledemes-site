"""Shared helpers for the OpenAlex Wrapped scripts: API calls, a local cache, small utilities.

Standard library only. Set OPENALEX_API_KEY in the environment before running.
Every API answer is cached under ../cache/ as it came, so a rerun repeats nothing; delete that folder to pull fresh numbers.
The cache is not shipped and must not be: raw answers about works hold author names and address text.
cache/PULLED holds the day the cache was started, which is the date the cards print.
"""
import csv, datetime, hashlib, io, json, math, os, time, urllib.error, urllib.parse, urllib.request

KEY = os.environ.get('OPENALEX_API_KEY')
BASE = 'https://api.openalex.org'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, 'cache')
RESULTS = os.path.join(ROOT, 'results')
YEAR = 2026
UA = {'User-Agent': 'openalex-wrapped/1.0'}
# "Papers": articles and reviews in a journal on the CWTS core list (the journals the Leiden Ranking counts)
PAPERS = 'type:article|review,primary_location.source.is_core:true'
PAPERS_OQL = "type is ([article](article) or [review](review)) and it's in a CWTS core source"
ARTREV = 'type:article|review'
ARTREV_OQL = 'type is ([article](article) or [review](review))'
# What a publisher is compared against: articles and reviews in a journal, any journal. Without the last part the count also takes
# in about a million repository records and records with no source that OpenAlex types as articles.
IN_JOURNALS = 'type:article|review,primary_location.source.type:journal'
os.makedirs(CACHE, exist_ok=True)


def pulled():
    """The day the cache was started: the date of the data. A rerun from the cache on a later day prints this date, not that day's."""
    p = os.path.join(CACHE, 'PULLED')
    if not os.path.exists(p):
        with open(p, 'w') as f: f.write(datetime.date.today().isoformat())
    return datetime.date.fromisoformat(open(p).read().strip())


def _fetch(url, tries=6, timeout=120):
    """One call. Returns (body, headers); the headers object finds a name whatever its capitals."""
    if not KEY: raise SystemExit('Set OPENALEX_API_KEY first (see https://help.openalex.org/api/).')
    full = url + ('&' if '?' in url else '?') + 'api_key=' + urllib.parse.quote(KEY.strip(), safe='')
    err = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(full, headers=UA), timeout=timeout) as r:
                return r.read(), r.headers
        except urllib.error.HTTPError as e:
            body = e.read()[:600].decode(errors='replace')
            slow = 'query_too_slow' in body      # the 11-second limit depends on load: the same query often passes a minute later
            if e.code in (400, 401, 403, 404) and not slow: raise RuntimeError(f'HTTP {e.code}: {body}')
            err = RuntimeError(f'HTTP {e.code}: {body}'); time.sleep(30 if slow else (15 if e.code == 429 else 3) * (attempt + 1))
        except Exception as e:
            err = e; time.sleep(3 * (attempt + 1))
    raise err


def _cached(key, make):
    fn = os.path.join(CACHE, hashlib.sha1(key.encode()).hexdigest() + '.json')
    if os.path.exists(fn): return json.load(open(fn))
    pulled(); data = make(); tmp = f'{fn}.{os.getpid()}.{time.monotonic_ns()}.tmp'
    with open(tmp, 'w') as f: json.dump(data, f)
    os.replace(tmp, fn)          # written whole or not at all: a run stopped halfway leaves no broken file
    return data


def get(path, **params):
    """One REST call, e.g. get('/works', filter='publication_year:2026', per_page=1)."""
    url = BASE + path + '?' + urllib.parse.urlencode(params)
    return _cached(url, lambda: json.loads(_fetch(url)[0]))


def count(filt, entity='works'):
    return get('/' + entity, filter=filt, per_page=1)['meta']['count']


def group(filt, by, entity='works', top_only=False):
    """Groups of a group_by. Each row: {'key', 'key_display_name', 'count'}.
    All of them by default (following the cursor, in key order); top_only=True gives the 200 largest instead, and never more than 200."""
    if top_only:
        out = get('/' + entity, filter=filt, group_by=by, per_page=200)['group_by']
    else:
        out, cur = [], '*'
        while cur:
            d = get('/' + entity, filter=filt, group_by=by, per_page=200, cursor=cur)
            out += d['group_by']; cur = d['meta'].get('next_cursor')
            if not d['group_by']: break
    return [g for g in out if g['key'] not in (None, 'unknown')]


def short(key):
    return str(key).rsplit('/', 1)[-1]


def oql(q, tries=8, **params):
    """An OQL query answered as JSON (summary, groups or rows). Extra parameters (per_page, page) go on the URL."""
    def make():
        url = BASE + '/?' + urllib.parse.urlencode(dict(oql=q, **params))
        return json.loads(_fetch(url, tries=tries, timeout=180)[0])
    return _cached('oql|' + q + '|' + json.dumps(params, sort_keys=True), make)


def oql_exact(q):
    """The meta of an OQL count, after checking that the API counted rather than sampled.
    A citation query is answered from a sample when both sides are large (more than about 30,000 citing works and 450,000 cited works)."""
    m = oql(q)['meta']
    if m.get('approximate'):
        raise SystemExit('The API answered this query from a sample, not a count:\n  ' + q + '\n  ' + (m.get('estimate') or {}).get('message', ''))
    return m


def oql_works(q, tries=8):
    """Every row of an OQL list of works (200 a page). Returns (meta of page 1, rows)."""
    first = oql(q, tries=tries, per_page=200, page=1); rows = list(first['results']); page = 1
    while len(rows) < (first['meta'].get('count') or 0) and len(first['results']) == 200:
        page += 1; more = oql(q, tries=tries, per_page=200, page=page)['results']
        if not more: break
        rows += more
    return first['meta'], rows


def oql_rows(q):
    """An OQL query with groups, read as CSV page by page. Returns a list of dicts."""
    def make():
        rows, cur = [], '*'
        while cur:
            url = BASE + '/?' + urllib.parse.urlencode({'oql': q, 'format': 'csv', 'cursor': cur})
            body, head = _fetch(url, tries=8, timeout=180)
            page = list(csv.DictReader(io.StringIO(body.decode())))
            rows += page; nxt = head.get('X-Next-Cursor')
            cur = nxt if (nxt and page) else None
        return rows
    return _cached('oqlcsv|' + q, make)


def institutions(ids):
    """{id: {name, type, country, lineage}} for a list of institution ids (50 per call)."""
    out = {}
    ids = sorted(set(ids))
    for k in range(0, len(ids), 50):
        d = get('/institutions', filter='openalex:' + '|'.join(ids[k:k + 50]), per_page=50, select='id,display_name,type,country_code,lineage')
        for x in d['results']:
            out[short(x['id'])] = dict(name=x['display_name'], type=x['type'], country=x['country_code'], lineage=[short(l) for l in x.get('lineage') or []])
    return out


def save(name, obj):
    """Write results/<name>.json (creating folders)."""
    p = os.path.join(RESULTS, name + '.json'); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w'), indent=1, ensure_ascii=False); return p


def load(name):
    return json.load(open(os.path.join(RESULTS, name + '.json')))


def save_csv(name, header, rows):
    p = os.path.join(RESULTS, name + '.csv'); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    return p


def load_csv(name):
    with open(os.path.join(RESULTS, name + '.csv'), newline='') as f: return list(csv.DictReader(f))


def overlap(a, b):
    """Shared share of two count tables: for each key, the smaller of the two shares, added up (0 to 1).
    math.fsum gives the same answer whatever the order of the keys and the version of Python."""
    ta, tb = sum(a.values()), sum(b.values())
    if not ta or not tb: return 0.0
    return math.fsum(min(a.get(k, 0) / ta, b.get(k, 0) / tb) for k in set(a) | set(b))
