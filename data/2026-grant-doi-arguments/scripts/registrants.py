"""Per grant-DOI registrant: prefix(es), first/last DOI creation date, DOIs created per year,
funder ids named in the records, award-number examples. Reads the 4 Dec audit's raw downloads."""
import gzip, json, collections, csv, sys, os
from common import RAW, HERE
OUT = os.path.join(HERE, 'data'); os.makedirs(OUT, exist_ok=True)
reg = collections.defaultdict(lambda: {'n':0,'prefixes':collections.Counter(),'years':collections.Counter(),
    'first':None,'last':None,'funders':collections.Counter(),'award_ex':[], 'award_start_years':collections.Counter()})
for line in gzip.open(f'{RAW}/crossref_grants_full.jsonl.gz','rt'):
    d = json.loads(line)
    key = ('crossref', d['member'], d['publisher'])
    r = reg[key]; r['n'] += 1
    r['prefixes'][d['prefix']] += 1
    c = d['created']['date-time'][:10]
    r['years'][c[:4]] += 1
    r['first'] = min(r['first'] or c, c); r['last'] = max(r['last'] or c, c)
    for p in d.get('project', []):
        for f in p.get('funding', []):
            fu = f.get('funder', {})
            for i in fu.get('id', []) or []:
                r['funders'][(i.get('id'), fu.get('name'))] += 1
    aw = d.get('award')
    if aw and len(r['award_ex']) < 4: r['award_ex'].append(f"{d['DOI']} -> {aw}")
    st = d.get('award-start', {}).get('date-parts', [[None]])[0][0]
    if st: r['award_start_years'][str(st)] += 1
for line in gzip.open(f'{RAW}/datacite_awards_full.jsonl.gz','rt'):
    d = json.loads(line)
    a = d.get('attributes', d)
    rel = d.get('relationships', {})
    client = (rel.get('client', {}).get('data') or {}).get('id') or a.get('clientId')
    key = ('datacite', client, a.get('publisher') if isinstance(a.get('publisher'), str) else (a.get('publisher') or {}).get('name'))
    r = reg[key]; r['n'] += 1
    doi = a.get('doi') or d.get('id')
    r['prefixes'][doi.split('/')[0].lower()] += 1
    c = (a.get('created') or a.get('registered') or '')[:10]
    if c:
        r['years'][c[:4]] += 1
        r['first'] = min(r['first'] or c, c); r['last'] = max(r['last'] or c, c)
    for fr in a.get('fundingReferences', []) or []:
        r['funders'][(fr.get('funderIdentifier'), fr.get('funderName'))] += 1
        if fr.get('awardNumber') and len(r['award_ex']) < 4: r['award_ex'].append(f"{doi} -> {fr.get('awardNumber')}")
rows = []
for (src, mem, pub), r in sorted(reg.items(), key=lambda kv: -kv[1]['n']):
    rows.append({'source':src,'member':mem,'publisher':pub,'dois':r['n'],
      'prefixes':';'.join(f'{p}:{n}' for p,n in r['prefixes'].most_common()),
      'first_created':r['first'],'last_created':r['last'],
      'created_by_year':';'.join(f'{y}:{n}' for y,n in sorted(r['years'].items())),
      'award_start_years':';'.join(f'{y}:{n}' for y,n in sorted(r['award_start_years'].items())),
      'top_funder_ids':' | '.join(f'{i} {nm} ({n})' for (i,nm),n in r['funders'].most_common(3)),
      'award_examples':' | '.join(r['award_ex'][:3])})
with open(f'{OUT}/registrants.csv','w',newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows[:45]:
    print(f"{r['source'][:2]} {r['dois']:>6} {r['first_created']} {r['publisher'][:45]:45} {r['prefixes'][:28]:28} | {r['created_by_year'][:90]}")
    print(f"      awards: {r['award_examples'][:200]}")
