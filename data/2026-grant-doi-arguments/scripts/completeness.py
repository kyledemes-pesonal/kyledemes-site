"""Metadata check: which fields do grant DOI records carry? Every Crossref grant record and DataCite award record
(4 Dec 2026 downloads), test accounts excluded. Output: results/record_completeness.csv (per registrant + ALL)."""
import gzip, json, os, collections, csv
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from common import RAW
F = ['title', 'description', 'amount', 'amount_with_currency', 'start_date', 'end_date', 'investigator', 'investigator_orcid', 'institution', 'institution_ror', 'funder_id', 'award_number']
stats = collections.defaultdict(collections.Counter)
def add(key, has):
    for k in (key, ('ALL',)):
        stats[k]['records'] += 1
        for f in F: stats[k][f] += bool(has.get(f))
with gzip.open(f'{RAW}/crossref_grants_full.jsonl.gz', 'rt') as f:
    for l in f:
        r = json.loads(l)
        if r.get('member') == '7822' or r['DOI'].startswith(('10.5555/', '10.32013/')): continue
        ps = r.get('project') or []
        people = [x for p in ps for k in ('lead-investigator', 'co-lead-investigator', 'investigator') for x in p.get(k) or []]
        people += [x for p in ps for x in p.get('recipient') or [] if x.get('type') == 'person']
        affs = [a for x in people for a in x.get('affiliation') or []]
        amt = [p.get('award-amount') for p in ps if p.get('award-amount')] + [fd.get('award-amount') or fd.get('funding-amount') for p in ps for fd in p.get('funding') or [] if fd.get('award-amount') or fd.get('funding-amount')]
        add(('crossref', r.get('publisher')), dict(
            title=any(p.get('project-title') for p in ps), description=any(p.get('project-description') for p in ps),
            amount=any(a.get('amount') for a in amt), amount_with_currency=any(a.get('amount') and a.get('currency') for a in amt),
            start_date=bool(r.get('award-start') or any(p.get('award-start') for p in ps)), end_date=bool(r.get('award-end') or any(p.get('award-end') for p in ps)),
            investigator=bool(people), investigator_orcid=any(x.get('ORCID') for x in people),
            institution=bool(affs), institution_ror=any(i.get('id-type') == 'ROR' for a in affs for i in a.get('id') or []),
            funder_id=any(fd.get('funder', {}).get('id') or fd.get('funder', {}).get('DOI') for p in ps for fd in p.get('funding') or []),
            award_number=bool(r.get('award'))))
with gzip.open(f'{RAW}/datacite_awards_full.jsonl.gz', 'rt') as f:
    for l in f:
        a = json.loads(l)['attributes']
        pub = (a.get('publisher') or {}).get('name')
        if pub and 'test' in pub.lower(): continue
        people = a.get('creators') or []
        affs = [x for p in people for x in p.get('affiliation') or []]
        dates = {d.get('dateType') for d in a.get('dates') or []}
        add(('datacite', pub), dict(
            title=bool(a.get('titles')), description=bool(a.get('descriptions')), amount=False, amount_with_currency=False,
            start_date=bool(dates & {'Valid', 'Available', 'Accepted'}), end_date=False,
            investigator=any(p.get('nameType') != 'Organizational' for p in people),
            investigator_orcid=any(n.get('nameIdentifierScheme') == 'ORCID' for p in people for n in p.get('nameIdentifiers') or []),
            institution=bool(affs), institution_ror=any('ror.org' in (x.get('affiliationIdentifier') or '') for x in affs),
            funder_id=any(fr.get('funderIdentifier') for fr in a.get('fundingReferences') or []),
            award_number=any(fr.get('awardNumber') for fr in a.get('fundingReferences') or []) or bool(a.get('identifiers'))))
rows = []
for k, c in stats.items():
    n = c['records']
    rows.append(dict(source=k[0], registrant=k[1] if len(k) > 1 else 'ALL', records=n, **{f'pct_{f}': round(100 * c[f] / n, 1) for f in F}))
rows.sort(key=lambda r: -r['records'])
with open(f'{HERE}/results/record_completeness.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows[:16]: print(r['registrant'][:40].ljust(40), r['records'], ' '.join(f"{f[:6]}={r['pct_'+f]}" for f in F))
