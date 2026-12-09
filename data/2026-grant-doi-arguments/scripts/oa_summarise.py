"""Summarise data/oa_tei_sample.jsonl (OpenAlex GROBID full text) per funder-year and a before/after headline.
Denominator: sampled articles/reviews OpenAlex links to the funder, with TEI, not on a funder-owned platform."""
import sys, os, json, csv, collections
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE
IN = f'{HERE}/data/oa_tei_sample.jsonl'
rows = [json.loads(l) for l in open(IN)]
g = collections.defaultdict(list)
for r in rows:
    if r.get('missing') or r['platform']: continue
    g[(r['funder'], r['year'])].append(r)
def stats(rs):
    n = len(rs)
    if not n: return None
    doi = [bool(r['doi_reg'] or r['doi_unreg']) for r in rs]
    num = [bool(r['ids_near']) for r in rs]
    pct = lambda xs: round(100 * sum(xs) / n, 1)
    named = [r for r in rs if r['names_funder']]
    nn = len(named)
    return dict(n=n,
                pct_author_section=pct([r['has_author_section'] for r in rs]),
                pct_names_funder=pct([r['names_funder'] for r in rs]),
                pct_grant_doi=pct(doi),
                pct_registered_doi=pct([bool(r['doi_reg']) for r in rs]),
                pct_grant_number=pct(num),
                pct_doi_and_number=pct([a and b for a, b in zip(doi, num)]),
                pct_doi_only=pct([a and not b for a, b in zip(doi, num)]),
                pct_correct_id=pct([a or b for a, b in zip(doi, num)]),
                pct_doi_anywhere=pct([bool(r['any_doi']) for r in rs]),
                pct_doi_in_refs=pct([bool(r['ref_doi']) for r in rs]),
                n_names_funder=nn,
                pct_correct_id_of_naming=round(100 * sum(bool(r['doi_reg'] or r['doi_unreg'] or r['ids_near']) for r in named) / nn, 1) if nn else None,
                pct_grant_doi_of_naming=round(100 * sum(bool(r['doi_reg'] or r['doi_unreg']) for r in named) / nn, 1) if nn else None)
os.makedirs(f'{HERE}/results', exist_ok=True)
out = []
for (s, y), rs in sorted(g.items()):
    st = stats(rs); out.append(dict(funder=s, year=y, first_grant_doi=FUNDERS[s]['first_doi'], **st))
with open(f'{HERE}/results/oa_ack_by_funder_year.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
# headline: sample years before the funder's first grant DOI (last 3 of them) vs 2025-26 pooled
head = []
for s in FUNDERS:
    ys = sorted({y for (f, y) in g if f == s})
    if not ys: continue
    start = int(FUNDERS[s]['first_doi'][:4])
    before = [y for y in ys if y < start][-3:]
    after = [y for y in ys if y >= 2025]
    b = stats([r for y in before for r in g[(s, y)]]); a = stats([r for y in after for r in g[(s, y)]])
    if not a: continue
    head.append(dict(funder=s, first_grant_doi=FUNDERS[s]['first_doi'], before_years='+'.join(map(str, before)), n_before=b and b['n'],
                     correct_id_before=b and b['pct_correct_id'], number_before=b and b['pct_grant_number'],
                     n_2025_26=a['n'], grant_doi_2025_26=a['pct_grant_doi'], doi_only_2025_26=a['pct_doi_only'],
                     number_2025_26=a['pct_grant_number'], correct_id_2025_26=a['pct_correct_id'],
                     names_funder_2025_26=a['pct_names_funder'], grant_doi_of_naming_2025_26=a['pct_grant_doi_of_naming'],
                     correct_id_of_naming_2025_26=a['pct_correct_id_of_naming']))
head.sort(key=lambda h: -h['grant_doi_2025_26'])
with open(f'{HERE}/results/oa_ack_headline.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(head[0])); w.writeheader(); w.writerows(head)
for h in head: print(h)
