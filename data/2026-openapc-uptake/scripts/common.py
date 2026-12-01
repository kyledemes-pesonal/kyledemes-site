"""Shared paths, API helper, DOI cleaning and exchange rates. Standard library only."""
import csv, json, os, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'cache')      # raw downloads and article-level files (not published)
RESULTS = os.path.join(ROOT, 'results')  # aggregates only
os.makedirs(CACHE, exist_ok=True)
os.makedirs(RESULTS, exist_ok=True)
OPENAPC_COMMIT = 'fb5cb04781440755c89bfe74188ce09c6842fdfe'  # OpenAPC master on 29 Nov 2026 (26 Nov data update)
API = 'https://api.openalex.org'
KEY = os.environ.get('OPENALEX_API_KEY', '')  # optional; raises the rate limit


def cache(name):
    return os.path.join(CACHE, name)


def result(name):
    return os.path.join(RESULTS, name)


def get(path, params, tries=7):
    """GET an OpenAlex endpoint. Retries 429 and 5xx; raises on other errors so nothing is dropped silently."""
    p = dict(params)
    if KEY:
        p['api_key'] = KEY
    url = f'{API}/{path}?' + urllib.parse.urlencode(p)
    for a in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                raise
            err = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err = e
        time.sleep(2 ** a)
    raise err


def clean_doi(d):
    """Lowercase; drop URL prefixes, '#...' fragments and trailing punctuation that break the API's filter syntax."""
    d = (d or '').strip().lower()
    if d in ('', 'na'):
        return ''
    for pre in ('https://doi.org/', 'http://doi.org/', 'http://dx.doi.org/', 'doi:'):
        if d.startswith(pre):
            d = d[len(pre):]
    d = d.split('#')[0].rstrip('.,;?').replace('|', '')
    return d


def read_csv(name):
    with open(cache(name), encoding='utf-8') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def ecb_rates():
    """{currency: {year: units of currency per euro}} from the ECB annual averages (00_download.py)."""
    out = {}
    for r in read_csv('ecb_annual_rates.csv'):
        out.setdefault(r['CURRENCY'], {})[int(r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
    return out


def to_eur(value, currency, value_usd, year, fx):
    """A list price in euros at the ECB average rate for `year` (latest year if later). value_usd only as a fallback."""
    if value is None:
        return None
    value = float(value)
    if value <= 0:
        return None
    if currency == 'EUR':
        return value
    rates = fx.get(currency)
    if rates:
        return value / rates[min(year, max(rates))]
    if value_usd:
        usd = fx['USD']
        return float(value_usd) / usd[min(year, max(usd))]
    return None
