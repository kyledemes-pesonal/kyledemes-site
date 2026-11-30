"""The check behind "two in three": a random sample of 200 Canadian 2024 articles/reviews with full text (seed 2029), the
data statement pulled from each paper's full text (OpenAlex content API, GROBID XML; needs OPENALEX_API_KEY), and whether
the full-text searches flag it. Saves flags only (validation_200.csv); statement text is not kept because it can include
people's contact details. A re-run draws a slightly different sample as OpenAlex changes; validation_200.csv lists the
sample used on 29 Nov 2026. Note: these flags use the narrower repository search of the first draft (names only)."""
import csv, html, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from q import BASE, KEY, get
TERMS = {'das': '"data availability" OR "availability of data" OR "data accessibility" OR "data access statement" OR "data sharing statement"',
         'repo': 'zenodo OR figshare OR dryad OR "osf.io" OR "open science framework" OR dataverse OR "mendeley data" OR "doi.org/10.5683" OR '
                 '"federated research data repository" OR "10.20383" OR "gene expression omnibus" OR "sequence read archive" OR dbgap OR bioproject OR '
                 'proteomexchange OR "european nucleotide archive" OR arrayexpress'}
REPO = re.compile(r'zenodo|figshare|dryad|osf\.io|open science framework|dataverse|mendeley data|10\.5683|federated research data|10\.20383|'
                  r'gene expression omnibus|sequence read archive|dbgap|bioproject|proteomexchange|european nucleotide|arrayexpress', re.I)
HEAD = re.compile(r'data (availability|accessibility|access|sharing)|availability of (data|materials)|code availability', re.I)
txt = lambda s: html.unescape(re.sub(r'<[^>]+>', ' ', s))
works = get('works', filter=BASE + ',institutions.country_code:CA,publication_year:2024,has_fulltext:true,has_content.grobid_xml:true',
            sample=200, seed=2029, per_page=200, select='id')['results']
ids = [w['id'].split('/')[-1] for w in works]
flag = {}
for m, t in TERMS.items():
    hits = set()
    for i in range(0, len(ids), 50):
        r = get('works', filter='openalex:' + '|'.join(ids[i:i + 50]) + ',fulltext.search:' + t, per_page=50, select='id')
        hits |= {x['id'].split('/')[-1] for x in r['results']}
    flag[m] = hits
rows = []
for wid in ids:
    with urllib.request.urlopen(f'https://content.openalex.org/works/{wid}.grobid-xml?api_key={KEY}', timeout=60) as r:
        x = r.read().decode('utf-8', 'replace')
    das = [txt(d) for d in re.findall(r'<div[^>]*type="availability"[^>]*>(.*?)</div>', x, re.S)]
    for div in re.findall(r'<div[^>]*>(.*?)</div>', x, re.S):
        h = re.search(r'<head[^>]*>(.*?)</head>', div, re.S)
        if h and HEAD.search(txt(h.group(1))): das.append(txt(div))
    t = ' '.join(das)
    rows.append({'openalex_id': wid, 'statement_found_in_full_text': int(bool(t)), 'repository_named_in_statement': int(bool(REPO.search(t))),
                 'search_flags_statement': int(wid in flag['das']), 'search_flags_repository': int(wid in flag['repo'])})
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validation_200.csv'), 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
