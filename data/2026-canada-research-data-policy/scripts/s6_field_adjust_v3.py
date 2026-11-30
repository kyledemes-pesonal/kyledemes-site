"""Field-mix check: for each group and year (2020, 2025), papers with full text and papers naming a repository, by
OpenAlex primary_topic field (26 fields). Direct standardization to the world full-text field mix of the same year."""
import json
from concurrent.futures import ThreadPoolExecutor
from q import *
from s1_panel_v3 import MEASURES, groups
G = groups()
def job(a):
    name, y, m = a
    gf = G[name]
    filt = BASE + f',has_fulltext:true,publication_year:{y}' + (',' + gf if gf else '') + (',' + MEASURES[m] if m != 'n' else '')
    return name, y, m, {k.split('/')[-1]: c for k, _, c in group(filt, 'primary_topic.field.id')}
tasks = [(n, y, m) for n in G for y in (2020, 2025) for m in ("n", "any_repo")]
out = {}
with ThreadPoolExecutor(3) as ex:
    for name, y, m, d in ex.map(job, tasks):
        out.setdefault(name, {}).setdefault(str(y), {})[m] = d
save('s6_field_mix_v3.json', out)
w = {y: out['world'][str(y)]['n'] for y in (2020, 2025)}
res = {}
for name, v in out.items():
    r = {}
    for y in (2020, 2025):
        n, k = v[str(y)]['n'], v[str(y)]['any_repo']
        tot = sum(w[y].values())
        num = den = 0
        for f, wn in w[y].items():
            if n.get(f, 0) >= 30:
                num += wn * k.get(f, 0) / n[f]; den += wn
        r[str(y)] = {'raw': 100 * sum(k.values()) / sum(n.values()), 'adj': 100 * num / den if den else None, 'covered': den / tot}
    res[name] = r
save('s6_field_adjusted_v3.json', res)
for name, r in res.items():
    print('%-24s raw %5.1f -> %5.1f   adj %5.1f -> %5.1f  (cov %.2f)' % (name, r['2020']['raw'], r['2025']['raw'], r['2020']['adj'], r['2025']['adj'], r['2025']['covered']))
