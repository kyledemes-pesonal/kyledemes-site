"""Counts behind the closing section: funders and awards in OpenAlex, and the distinct sources (provenance) its award
records come from. Output: results/funders_and_sources.json"""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import oa, HERE
# Sources counted as NOT a funder's own grant data: grant DOI records and paper funding metadata at Crossref and
# DataCite, funding metadata from PubMed and Europe PMC, third-party aggregators (Dimensions, OpenAIRE), and funder
# lists passed on through Europe PMC's grant lookup (Grist). Everything else is read from a funder's own data.
NOT_FUNDER_OWN = ('crossref_work', 'datacite', 'pubmed_work_funders', 'europepmc_work_funders',
                  'dimensions_', 'openaire_', '_europepmc_grist')
funders = oa('funders?per_page=1')['meta']['count']
awards = oa('awards?per_page=1')['meta']['count']
groups, cursor = [], '*'
while cursor:
    d = oa('awards?group_by=provenance&per_page=200&cursor=' + urllib.parse.quote(cursor))
    groups += d['group_by']; cursor = d['meta'].get('next_cursor')
prov = sorted(((g['key'], g['count']) for g in groups), key=lambda x: -x[1])
other = [p for p in prov if any(t in p[0] for t in NOT_FUNDER_OWN)]
out = dict(funders=funders, awards=awards, award_sources=len(prov), not_funder_own=len(other),
           funder_own=len(prov) - len(other), not_funder_own_list=other, sources=prov)
os.makedirs(f'{HERE}/results', exist_ok=True)
json.dump(out, open(f'{HERE}/results/funders_and_sources.json', 'w'), indent=1)
print({k: v for k, v in out.items() if k not in ('sources', 'not_funder_own_list')}); print(other)
