"""Shared OpenAlex API helper. Set OPENALEX_API_KEY in the environment (optional; raises the rate limit).
Set OA_CACHE to a folder to keep raw responses and rerun offline."""
import os, json, time, hashlib, urllib.parse, urllib.request, urllib.error
KEY = os.environ.get('OPENALEX_API_KEY')
BASE = 'https://api.openalex.org'
CACHE = os.environ.get('OA_CACHE')
if CACHE:
    os.makedirs(CACHE, exist_ok=True)


def get(path, **params):
    url = BASE + path + '?' + urllib.parse.urlencode(params)
    fn = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + '.json') if CACHE else None
    if fn and os.path.exists(fn):
        return json.load(open(fn))
    full = url + ('&api_key=' + KEY if KEY else '')
    err = None
    for attempt in range(8):
        try:
            req = urllib.request.Request(full, headers={'User-Agent': 'bc-mining-analysis/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
            if fn:
                json.dump(data, open(fn, 'w'))
            return data
        except urllib.error.HTTPError as e:
            err = e
            if e.code in (400, 403, 404):
                raise
            time.sleep((15 if e.code == 429 else 3) * (attempt + 1))
        except Exception as e:
            err = e
            time.sleep(3 * (attempt + 1))
    raise err


def count(filt):
    return get('/works', filter=filt, per_page=1)['meta']['count']


def group(filt, by):
    return get('/works', filter=filt, group_by=by)['group_by']
