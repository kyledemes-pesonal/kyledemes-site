"""Precision check (3 Dec 2026) of the title-term part T (kwdefs.kw_title_filter, bare 'mining' dropped 25 Nov):
random sample of 150 articles 2016-2025 matching T, written to ../checks/sample_T_2026-12-03.tsv for a title-only hand read.
Standard library only; API key (optional) from env var OPENALEX_API_KEY. Run from scripts/."""
import os, json, csv, urllib.parse, urllib.request
from kwdefs import kw_title_filter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'checks', 'sample_T_2026-12-03.tsv')
F = f'{kw_title_filter()},type:article,publication_year:2016-2025'
params = {'filter': F, 'sample': 150, 'seed': 20261203, 'per_page': 150, 'select': 'id,title,publication_year'}
key = os.environ.get('OPENALEX_API_KEY')
if key: params['api_key'] = key
url = 'https://api.openalex.org/works?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'User-Agent': 'bc-mining-analysis/1.0'})
with urllib.request.urlopen(req, timeout=120) as r:
    data = json.loads(r.read())
print('sampled:', len(data['results']))  # with sample=, meta.count is the sample size, not the T total
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['id', 'year', 'title'])
    for x in data['results']:
        w.writerow([x['id'].rsplit('/', 1)[-1], x['publication_year'], ' '.join((x['title'] or '').split())])
print('wrote', OUT)
