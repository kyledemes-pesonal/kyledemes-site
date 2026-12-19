"""Where do APCs on Canadian-corresponding articles go? List-price APC money by the country of the publisher at the
top of each journal's OpenAlex host lineage, by field, 2024.
Population: same as analyze.py Q3 (articles and reviews, 2024, gold or hybrid, Canadian corresponding author, list price).
Country: the top-level publisher's OpenAlex country_codes (first listed); institution hosts use the institution's
country_code. Lookups cached in data/publisher_countries.json.  Run: python3 apc_destination.py
Output: apc_destination.json (unrounded), apc_destination.md (rounded tables)."""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):  # analyze prints its tables on import
    from analyze import FX, FIELD, is_cc, is_erudit, D, CA_SRC, load_works, BACKFILE
from oax import get, url

# Head-office overrides where OpenAlex's country_codes list offices rather than the head office
OVERRIDE = {'P4310320595': ['US'],   # Wiley: OpenAlex lists GB, AU; John Wiley & Sons, Inc. is headquartered in Hoboken, NJ
            'P4320800640': ['CA'],   # Canadian Institute of Forestry: no country in OpenAlex
            'P4310321769': ['DE']}   # Walter de Gruyter: no country in OpenAlex (Berlin)

ws = [w for w in load_works(2024) if w['src'] not in BACKFILE]  # price adjustments as in analyze.py
pop = [w for w in ws if is_cc(w) and w['oa_status'] in ('gold', 'hybrid')]


def top(w):
    lin = w.get('host_lineage') or []
    return lin[-1] if lin else (w.get('host') or None)


def top_name(w):
    n = w.get('host_lineage_names') or []
    return n[-1] if n else (w.get('host_name') or '(no publisher recorded)')


ids = sorted({top(w) for w in pop if top(w)})
cache_p = D('data/publisher_countries.json')
cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
todo = [i for i in ids if i not in cache]
for kind, pre in (('publishers', 'P'), ('institutions', 'I')):
    batch = [i for i in todo if i.startswith(pre)]
    for k in range(0, len(batch), 50):
        chunk = batch[k:k + 50]
        sel = 'id,display_name,country_codes' if kind == 'publishers' else 'id,display_name,country_code'
        r = get(kind, filter='openalex:' + '|'.join(chunk), per_page=50, select=sel)
        for x in r['results']:
            i = x['id'].split('/')[-1]
            cc = x.get('country_codes') if kind == 'publishers' else ([x['country_code']] if x.get('country_code') else [])
            cache[i] = {'name': x['display_name'], 'country_codes': cc or []}
        for i in chunk:
            cache.setdefault(i, {'name': None, 'country_codes': [], 'not_found': True})
json.dump(cache, open(cache_p, 'w'), indent=1, ensure_ascii=False)

agg = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0]))   # field -> country -> [n, usd]
pubs = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0, None, None]))  # field -> top id -> [n, usd, name, cc]
missing = collections.Counter()
xt = collections.Counter()  # (field, CA-based journal, CA publisher) -> usd
for w in pop:
    f = FIELD.get(w['domain'])
    if not w['apc_list_usd']:
        missing[f] += 1
        continue
    t = top(w)
    cc = OVERRIDE.get(t) or (cache.get(t) or {}).get('country_codes') or []
    c = cc[0] if cc else '(no country)'
    xt[(f, w['src'] in CA_SRC, c == 'CA')] += w['apc_list_usd']
    agg[f][c][0] += 1
    agg[f][c][1] += w['apc_list_usd']
    p = pubs[f][t or '(none)']
    p[0] += 1; p[1] += w['apc_list_usd']; p[2] = top_name(w); p[3] = cc

out = {'population': 'articles+reviews 2024, gold or hybrid, Canadian corresponding author (analyze.is_cc), apc_list_usd > 0',
       'fx_cad_per_usd': FX, 'missing_list_price_n': dict(missing), 'by_field': {}}
L = ['# APC destination by publisher country, 2024 (list price, Canadian corresponding author)\n']
for f in ['SSH', 'STEM', 'Health', 'No domain']:
    tot = sum(v[1] for v in agg[f].values())
    rows = sorted(agg[f].items(), key=lambda kv: -kv[1][1])
    out['by_field'][f] = {'total_usd': tot, 'total_cad': tot * FX, 'n': sum(v[0] for v in agg[f].values()),
                          'countries': [{'cc': c, 'n': v[0], 'usd': v[1], 'cad': v[1] * FX, 'pct': 100 * v[1] / tot if tot else 0} for c, v in rows],
                          'top_publishers': [{'id': k, 'name': v[2], 'cc': v[3], 'n': v[0], 'usd': v[1], 'cad': v[1] * FX, 'pct': 100 * v[1] / tot if tot else 0}
                                             for k, v in sorted(pubs[f].items(), key=lambda kv: -kv[1][1])[:25]]}
    L.append(f'\n## {f}: ${tot * FX / 1e6:.1f}M CAD ({sum(v[0] for v in agg[f].values()):,} works with a list price; {missing[f]:,} without)\n')
    L.append('| country | works | CAD | share |\n|---|---|---|---|')
    for c, v in rows[:12]:
        L.append(f'| {c} | {v[0]:,} | ${v[1] * FX / 1e6:.2f}M | {100 * v[1] / tot:.1f}% |')
    L.append('\n| top publisher | country | works | CAD | share |\n|---|---|---|---|---|')
    for d in out['by_field'][f]['top_publishers'][:15]:
        L.append(f"| {d['name']} | {','.join(d['cc'] or [])} | {d['n']:,} | ${d['cad'] / 1e6:.2f}M | {d['pct']:.1f}% |")
out['ca_journal_x_ca_publisher_cad'] = {f'{f}|ca_journal={a}|ca_publisher={b}': v * FX for (f, a, b), v in sorted(xt.items())}
L.append('\n## CA-based journal x Canadian publisher (CAD)\n')
for (f, a, b), v in sorted(xt.items()):
    L.append(f'- {f}: CA-based journal={a}, Canadian publisher={b}: ${v * FX / 1e6:.2f}M')
json.dump(out, open(D('apc_destination.json'), 'w'), indent=1, ensure_ascii=False)
open(D('apc_destination.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
