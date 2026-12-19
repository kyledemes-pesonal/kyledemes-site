# Share of each large research country's 2025 articles with a co-author abroad (countries_distinct_count > 1).
import json
from oa import count
from defs import ART
out = {}
for c in ['CA', 'US', 'CN', 'GB', 'DE', 'FR', 'JP', 'IT', 'ES', 'AU', 'IN', 'KR', 'BR', 'NL', 'CH', 'SE']:
    base = f"{ART},publication_year:2025,institutions.country_code:{c}"
    t = count(base); i = count(base + ',countries_distinct_count:>1')
    out[c] = {'articles': t, 'intl': i, 'share': round(100 * i / t, 1)}
    print(c, out[c])
json.dump(out, open('../results/intl_share_peers.json', 'w'), indent=1)
