"""Shared helpers for this folder: OpenAlex API calls (key from the OPENALEX_API_KEY environment variable, optional),
retries, and saving to ../results/."""
import os, json, time, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, '..', 'results')
KEY = os.environ.get('OPENALEX_API_KEY')
# CIHR (and sub-units), NSERC, SSHRC, Canada Research Chairs, CERC, CFREF: the 12 OpenAlex funder records used in the
# earlier open access notes
TRI = ("F4320334506|F4320321563|F3340254956|F8543264415|F4320324195|F4320334593|F4320321487|"
       "F4320334617|F7697234222|F4320320994|F4320321481|F4320326644")
AG = {'cihr': "F4320334506|F4320321563|F3340254956|F8543264415|F4320324195",
      'nserc': "F4320334593|F4320321487", 'sshrc': "F4320334617|F7697234222"}
BASE = 'type:article|review'

def get(path, **params):
    if KEY:
        params['api_key'] = KEY
    url = 'https://api.openalex.org/' + path + '?' + urllib.parse.urlencode(params, safe=':,|!<>')
    for i in range(6):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return json.load(r)
        except Exception as e:
            if i == 5:
                raise
            time.sleep(20 * (i + 1))

def count(filt, **kw):
    return get('works', filter=filt, per_page=1, **kw)['meta']['count']

def by_year(filt, **kw):
    return {int(g['key']): g['count'] for g in get('works', filter=filt, group_by='publication_year', **kw)['group_by'] if g['key'].isdigit()}

def group(filt, by, **kw):
    return [(g['key'], g.get('key_display_name'), g['count']) for g in get('works', filter=filt, group_by=by, **kw)['group_by']]

def save(name, obj):
    os.makedirs(RESULTS, exist_ok=True)
    json.dump(obj, open(os.path.join(RESULTS, name), 'w'), indent=1)

def load(name):
    return json.load(open(os.path.join(RESULTS, name)))
