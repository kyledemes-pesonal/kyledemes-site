"""OpenAlex API helper (standard library only). Set OPENALEX_API_KEY in the environment; the key is sent with each
request and never printed or written to output. url() builds keyless, browser-checkable URLs for the record."""
import os, sys, json, time, urllib.request, urllib.parse, urllib.error

KEY = os.environ.get('OPENALEX_API_KEY')
if not KEY:
    sys.exit('Set OPENALEX_API_KEY (free from https://openalex.org/settings/api) before running these scripts.')
SAFE = ':,|!<>'


def get(path, **params):
    params['api_key'] = KEY
    full = 'https://api.openalex.org/' + path + '?' + urllib.parse.urlencode(params, safe=SAFE)
    err = None
    for i in range(6):
        try:
            req = urllib.request.Request(full, headers={'User-Agent': 'who-pays-for-oa-canada/1.0'})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if 400 <= e.code < 500 and e.code != 429 and i >= 2:  # 4xx: two quick retries (transient 400s happen), then fail
                raise RuntimeError(f'HTTP {e.code} for {path} {params.get("filter", "")[:200]}')
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * (i + 1))
    raise err


def url(path, **params):
    """Keyless URL a reader can paste into a browser."""
    return 'https://api.openalex.org/' + path + '?' + urllib.parse.urlencode(params, safe=SAFE)


def count(filt):
    return get('works', filter=filt, per_page=1)['meta']['count']


def group(filt, g):
    d = get('works', filter=filt, group_by=g)
    return [(str(x['key']).split('/')[-1], x.get('key_display_name'), x['count']) for x in d['group_by']], d['meta']
