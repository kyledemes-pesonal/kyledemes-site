# The two "megapartners" (the US and China) vs everyone else, for Canada's internationally co-authored articles.
# For each capability area and year (2010-2025), counts of Canadian articles with at least one co-author from another
# country, split into three groups that add up to 100%:
#   mega_only:    every foreign co-author is in the US and/or China
#   mixed:        a US or Chinese co-author plus at least one co-author from another country
#   others_only:  no US or Chinese co-author; every foreign co-author is from another country
# Also overlapping shares: with a US co-author, with a Chinese co-author, with a co-author from any other country.
# "Only" groups use countries_distinct_count: Canada + US alone = 2 countries, Canada + US + China alone = 3.
# Sensitivity: China counted with Hong Kong and Macao (OpenAlex codes them separately).
import json
from oa import group
from defs import ART, AREAS

def by_year(filt):
    return {int(g['key']): g['count'] for g in group(filt, 'publication_year')}

YEARS = range(2010, 2026)
out = {}
for slug, label, f in AREAS:
    base = f'{ART},publication_year:2010-2025,institutions.country_code:CA' + (',' + f if f else '')
    q = {
        'intl': base + ',countries_distinct_count:>1',
        'us': base + ',institutions.country_code:US',
        'cn': base + ',institutions.country_code:CN',
        'uscn': base + ',institutions.country_code:US,institutions.country_code:CN',
        'us_only': base + ',countries_distinct_count:2,institutions.country_code:US',
        'cn_only': base + ',countries_distinct_count:2,institutions.country_code:CN',
        'uscn_only': base + ',countries_distinct_count:3,institutions.country_code:US,institutions.country_code:CN',
        'cnhk': base + ',institutions.country_code:CN|HK|MO',
        'us_cnhk': base + ',institutions.country_code:US,institutions.country_code:CN|HK|MO',
    }
    raw = {k: by_year(v) for k, v in q.items()}
    rows = {}
    for y in YEARS:
        r = {k: raw[k].get(y, 0) for k in raw}
        mega_any = r['us'] + r['cn'] - r['uscn']
        mega_only = r['us_only'] + r['cn_only'] + r['uscn_only']
        r['mega_any'] = mega_any
        r['mega_only'] = mega_only
        r['mixed'] = mega_any - mega_only
        r['others_only'] = r['intl'] - mega_any
        r['others_any'] = r['intl'] - mega_only
        r['others_only_cnhk'] = r['intl'] - (r['us'] + r['cnhk'] - r['us_cnhk'])
        rows[y] = r
    out[slug] = {'label': label, 'filter': f, 'years': rows}
    p = {k: sum(rows[y][k] for y in range(2021, 2026)) for k in rows[2025]}
    pct = lambda k: 100 * p[k] / p['intl']
    print(f"{slug:10s} intl {p['intl']:6d}  US {pct('us'):5.1f}  CN {pct('cn'):5.1f}  others-any {pct('others_any'):5.1f}"
          f" | mega-only {pct('mega_only'):5.1f}  mixed {pct('mixed'):5.1f}  others-only {pct('others_only'):5.1f}"
          f" (with HK/MO as China {pct('others_only_cnhk'):5.1f})")
json.dump(out, open('../results/megapartners.json', 'w'), indent=1)
