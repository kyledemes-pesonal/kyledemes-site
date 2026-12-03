"""Shared OpenAlex API helper. Set OPENALEX_API_KEY in the environment (optional; raises the rate limit)."""
import os, json, time, urllib.request, urllib.parse
KEY = os.environ.get('OPENALEX_API_KEY')


def get(path, **params):
    if KEY:
        params['api_key'] = KEY
    url = 'https://api.openalex.org/' + path + '?' + urllib.parse.urlencode(params, safe=':,|!<>')
    err = None
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f'{err} :: {url.replace(KEY, "KEY") if KEY else url}')


def count(flt):
    return get('works', filter=flt, per_page=1)['meta']['count']


def group(flt, by, **kw):
    return get('works', filter=flt, group_by=by, **kw)['group_by']
