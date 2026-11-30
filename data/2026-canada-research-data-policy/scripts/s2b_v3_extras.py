"""v3 extras: (1) Canadian papers by funding status: tri-agency, another funder only, no funder recorded (funders.id:null);
(2) which repositories Canadian papers name, each counted the same way (name, web address and DOI prefix);
3 requests at a time. Output: data/s2b_v3_extras.json"""
from concurrent.futures import ThreadPoolExecutor
from q import *
from s1_panel_v3 import MEASURES, TRI
NOT_TRI = ','.join('funders.id:!' + i for i in TRI.split('|'))
FT = BASE + ',has_fulltext:true,publication_year:2012-2025,institutions.country_code:CA'
GROUPS = {'tri': 'funders.id:' + TRI, 'other_funder': NOT_TRI + ',funders.id:!null', 'no_funder': NOT_TRI + ',funders.id:null'}
REPOS = {
 'Zenodo': 'zenodo OR "zenodo.org" OR "10.5281"', 'Figshare': 'figshare OR "figshare.com" OR "10.6084"',
 'Dryad': 'dryad OR "datadryad.org" OR "10.5061"', 'OSF': '"osf.io" OR "open science framework" OR "10.17605"',
 'Harvard Dataverse': '"harvard dataverse" OR "dataverse.harvard.edu" OR "10.7910"', 'Mendeley Data': '"mendeley data" OR "data.mendeley.com" OR "10.17632"',
 'Borealis': '"10.5683" OR "borealisdata.ca" OR "borealis dataverse" OR "borealis data" OR "borealis repository" OR "scholars portal dataverse"',
 'FRDR': '"10.20383" OR "federated research data repository" OR frdr',
 'GitHub (code)': 'github', 'GEO, SRA, BioProject': '"gene expression omnibus" OR "sequence read archive" OR bioproject OR "www.ncbi.nlm.nih.gov/geo" OR "www.ncbi.nlm.nih.gov/sra" OR "geo accession"',
}
tasks = [('grp', g, m) for g in GROUPS for m in ('n', 'any_repo', 'any_repo_no_osf', 'das')] + [('repo', r, None) for r in REPOS]
def job(t):
    kind, k, m = t
    if kind == 'grp':
        return kind, k, m, by_year(FT + ',' + GROUPS[k] + (',' + MEASURES[m] if m != 'n' else ''))
    return kind, k, None, by_year(FT + ',fulltext.search:' + REPOS[k])
out = {'groups': {}, 'repos': {}}
with ThreadPoolExecutor(3) as ex:
    for kind, k, m, d in ex.map(job, tasks):
        if kind == 'grp': out['groups'].setdefault(k, {})[m] = d
        else: out['repos'][k] = d
save('s2b_v3_extras.json', out)
print('done')
