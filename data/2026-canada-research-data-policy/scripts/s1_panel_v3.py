"""Panel v3 (after the 29 Nov verification pass): extended repository terms (URL and DOI forms, found by the live-API check),
extended funder records (NIH institutes, EC framework programme records, ERC Horizon Europe record, UKRI with its councils),
a no-OSF variant, and counts by OA type for mix-fixed checks. Output: data/s1_panel_v3.json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from q import *

REPO_TERMS = ['zenodo', 'figshare', 'dryad', '"osf.io"', '"open science framework"', 'dataverse', '"mendeley data"',
              '"doi.org/10.5683"', '"federated research data repository"', '"10.20383"', '"gene expression omnibus"',
              '"sequence read archive"', 'dbgap', 'bioproject', 'proteomexchange', '"european nucleotide archive"', 'arrayexpress',
              '"zenodo.org"', '"figshare.com"', '"datadryad.org"', '"data.mendeley.com"', '"10.17632"', '"10.5683"',
              '"borealisdata.ca"', '"dataverse.harvard.edu"', '"10.7910"', '"10.5061"', '"10.6084"', '"10.5281"', '"10.17605"',
              '"www.ncbi.nlm.nih.gov/geo"', '"www.ncbi.nlm.nih.gov/sra"', '"www.ebi.ac.uk/ena"', '"www.ebi.ac.uk/pride"', '"geo accession"']
OSF = {'"osf.io"', '"open science framework"', '"10.17605"'}
MEASURES = {
 'das': 'fulltext.search:"data availability" OR "availability of data" OR "data accessibility" OR "data access statement" OR "data sharing statement"',
 'any_repo': 'fulltext.search:' + ' OR '.join(REPO_TERMS),
 'any_repo_no_osf': 'fulltext.search:' + ' OR '.join(t for t in REPO_TERMS if t not in OSF),
 'biomed': 'fulltext.search:"gene expression omnibus" OR "sequence read archive" OR dbgap OR bioproject OR proteomexchange OR "european nucleotide archive" OR arrayexpress OR "www.ncbi.nlm.nih.gov/geo" OR "www.ncbi.nlm.nih.gov/sra" OR "www.ebi.ac.uk/ena" OR "www.ebi.ac.uk/pride" OR "geo accession"',
}
NIH_IC = ("F4320337351 F4320309684 F4320310678 F4320338458 F4320337350 F4320337338 F4320337348 F4320337337 F4320337330 F4320337355 "
          "F4320309123 F4320338412 F4320316894 F4320337362 F4320337363 F4320337611 F4320337364 F4320337352 F4320337365 F4320337357 "
          "F4320337347 F4320337361 F4320337354 F4320337346 F4320337534 F4320337374 F4320337359 F4320337353 F4320337372 F4320337472 "
          "F4320337593 F4320337358 F4320337356 F4320337375 F4320337349 F4320337376 F4320337901 F4320337464 F4320338403 F4320337381 "
          "F4320337379 F4320306096").split()
EC_SUB = ("F4320332999 F4320334322 F4320334960 F4320334962 F4320338337 F4320338438 F4320338368 F4320338448 F4320337998 F4320338440 "
          "F4320337995 F4320338445 F4320338439 F4320338444 F4320338336 F4320337670 F4320338338 F4320337669 F4320337662 F4320337664 "
          "F4320338348 F4320338342 F4320338344 F4320338345 F4320338343 F4320338349 F4320337663 F4320338339 F4320338475 F4320334323").split()
UK_COUNCILS = "F4320334609 F4320334629 F4320334627 F4320334630 F4320334626 F4320334631 F4320334632 F4320335087".split()
J = '|'.join
FUNDERS = {
 'tri-agency': TRI, 'CIHR': AG['cihr'], 'NSERC': AG['nserc'], 'SSHRC': AG['sshrc'],
 'NIH': J(['F4320332161'] + NIH_IC), 'NSF (US)': 'F4320306076', 'European Commission': J(['F4320320300'] + EC_SUB),
 'ERC': 'F4320338335|F4320334678|F4320338352|F4320338453', 'UKRI and councils': J(['F4320314731'] + UK_COUNCILS),
 'EPSRC': 'F4320334627', 'MRC (UK)': 'F4320334626', 'NERC': 'F4320334631', 'BBSRC': 'F4320334629', 'ESRC': 'F4320334630',
 'Wellcome': 'F4320311904', 'Gates Foundation': 'F4320306137', 'ARC': 'F4320334704', 'NHMRC': 'F4320334705',
 'DFG': 'F4320320879', 'ANR': 'F4320320883', 'NWO': 'F4320321800', 'SNSF': 'F4320320924', 'JSPS': 'F4320334764', 'NSFC': 'F4320321001',
}
COUNTRIES = 'CA US GB NL DE FR SE NO FI CH AT AU JP ES IT KR'.split()
YEARS = 'publication_year:2012-2025'
FT = BASE + ',has_fulltext:true,' + YEARS
def neg(ids): return ','.join('funders.id:!' + i for i in ids.split('|'))
def groups():
    g = {'country:' + c: 'institutions.country_code:' + c for c in COUNTRIES}
    g.update({'funder:' + k: 'funders.id:' + f for k, f in FUNDERS.items()})
    g['ca:tri-agency'] = 'institutions.country_code:CA,funders.id:' + TRI
    g['ca:not-tri-agency'] = 'institutions.country_code:CA,' + neg(TRI)
    g['us:NIH'] = 'institutions.country_code:US,funders.id:' + FUNDERS['NIH']
    g['us:not-NIH'] = 'institutions.country_code:US,' + neg(FUNDERS['NIH'])
    g['world'] = ''
    return g
def job(a):
    name, gf, m, by = a
    filt = FT + (',' + gf if gf else '') + (',' + MEASURES[m] if m != 'n' else '')
    if by == 'year':
        return name, m, by, by_year(filt)
    out = {}
    for g in get('works', filter=filt, group_by='publication_year,oa_status')['group_by']:
        out[g['key']] = {s['key']: s['count'] for s in g['groups']}
    return name, m, by, out
if __name__ == '__main__':
    G = groups()
    tasks = [(n, f, m, 'year') for n, f in G.items() for m in ['n'] + list(MEASURES)]
    tasks += [(n, f, m, 'oa') for n, f in G.items() for m in ('n', 'any_repo')]
    out = {}
    with ThreadPoolExecutor(3) as ex:
        for name, m, by, d in ex.map(job, tasks):
            out.setdefault(name, {})[m if by == 'year' else m + '_by_oa'] = d
    save('s1_panel_v3.json', out)
    print('done', len(out))
