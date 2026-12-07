"""Mining regions counted the same way as BC: every institution OpenAlex places in the region (geo.region), not a
top-N list. For each region, articles 2016-2025 in U (S or T or P or J) with at least one author at any of its
institutions, deduplicated by work id across institution chunks and across the four parts.
-> results/regions_all.json (counts only)."""
from oa import get
from defs import ART
from union import SETS
import json, collections, sys
YALL = 'publication_year:2016-2025'
NAMED = ['CA|British Columbia', 'CA|Ontario', 'CA|Quebec', 'CA|Alberta', 'CA|Saskatchewan', 'AU|Western Australia',
         'AU|Queensland', 'AU|New South Wales', 'ZA|Gauteng', 'CL|Santiago Metropolitan', 'CL|Antofagasta', 'US|Colorado',
         'US|Arizona', 'US|Nevada', 'SE|Norrbotten', 'DE|Saxony', 'AT|Styria', 'FI|North Ostrobothnia', 'PL|Lesser Poland',
         'PL|Silesia', 'BR|Minas Gerais', 'PE|Lima', 'RU|Sverdlovsk Oblast', 'CN|Hunan', 'CN|Jiangsu', 'CN|Beijing']
CHUNK = 40


def institutions(cc):
    rows, cursor = [], '*'
    while cursor:
        r = get('/institutions', filter=f'country_code:{cc.lower()}', per_page=200, cursor=cursor,
                select='id,geo,lineage')
        rows += r['results']; cursor = r['meta'].get('next_cursor')
        if not r['results']:
            break
    return rows


def region_ids(rows, region):
    inreg = {x['id'].split('/')[-1] for x in rows if (x.get('geo') or {}).get('region') == region}
    out = []
    for x in rows:
        iid = x['id'].split('/')[-1]
        if iid not in inreg:
            continue
        lin = [l.split('/')[-1] for l in (x.get('lineage') or [])]
        # a child is already covered by the lineage filter on its parent when the parent is in the same region
        if any(p in inreg and p != iid for p in lin):
            continue
        out.append(iid)
    return sorted(out)


def articles(ids):
    years = {}
    for i in range(0, len(ids), CHUNK):
        L = 'authorships.institutions.lineage:' + '|'.join(ids[i:i + CHUNK])
        for lab in 'STPJ':
            cursor = '*'
            while cursor:
                r = get('/works', filter=f'{SETS[lab]},{ART},{YALL},{L}', per_page=200, cursor=cursor,
                        select='id,publication_year')
                for w in r['results']:
                    years[w['id'].split('/')[-1]] = w['publication_year']
                cursor = r['meta'].get('next_cursor')
                if not r['results']:
                    break
    return years


if __name__ == '__main__':
    only = sys.argv[1:]
    cache = {}
    out = {}
    for key in NAMED:
        if only and key not in only:
            continue
        cc, rn = key.split('|')
        if cc not in cache:
            cache[cc] = institutions(cc)
        ids = region_ids(cache[cc], rn)
        y = articles(ids)
        p1 = sum(1 for v in y.values() if v <= 2020)
        out[key] = {'n': len(y), 'p1_2016_20': p1, 'p2_2021_25': len(y) - p1, 'institutions': len(ids),
                    'institutions_in_country': len(cache[cc])}
        print(key, out[key], flush=True)
        json.dump(out, open('../results/regions_all.json', 'w'), indent=1)
