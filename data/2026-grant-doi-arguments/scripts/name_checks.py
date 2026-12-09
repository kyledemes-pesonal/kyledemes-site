"""Collisions: does a grant number travel with its funder's name? From the sampled full text (data/oa_tei_sample.jsonl,
funder platforms excluded): the share of papers whose acknowledgement or funding text names the funder OpenAlex links
them to (all papers, and those with such a section), and, of papers carrying one of the funder's real grant numbers
anywhere in that text, the share where one sits within 300 characters of the funder's name. Also (Citing) WWTF's 2025-26
papers that identify the grant, counting a DOI only if WWTF registered it.
Output: results/name_checks.csv"""
import sys, os, json, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE
rows = [json.loads(l) for l in open(f'{HERE}/data/oa_tei_sample.jsonl')]
papers = [r for r in rows if not r.get('missing') and not r['platform']]
with_section = [r for r in papers if r['has_author_section']]
with_number = [r for r in papers if r['ids_any']]
pct = lambda a, b: round(100 * a / b, 1)
out = [dict(measure='papers naming the funder OpenAlex links them to', papers=len(papers),
            yes=sum(r['names_funder'] for r in papers), pct=pct(sum(r['names_funder'] for r in papers), len(papers))),
       dict(measure='... of papers with an acknowledgement or funding section', papers=len(with_section),
            yes=sum(r['names_funder'] for r in with_section), pct=pct(sum(r['names_funder'] for r in with_section), len(with_section))),
       dict(measure='papers with a real grant number where one is within 300 characters of the funder name', papers=len(with_number),
            yes=sum(bool(r['ids_near']) for r in with_number), pct=round(100 * sum(bool(r['ids_near']) for r in with_number) / len(with_number), 2))]
w = [r for r in papers if r['funder'] == 'wwtf' and r['year'] in (2025, 2026)]
out.append(dict(measure='WWTF 2025-26 papers identifying the grant by a registered DOI or a real grant number', papers=len(w),
                yes=sum(bool(r['doi_reg'] or r['ids_near']) for r in w), pct=pct(sum(bool(r['doi_reg'] or r['ids_near']) for r in w), len(w))))
with open(f'{HERE}/results/name_checks.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o)
