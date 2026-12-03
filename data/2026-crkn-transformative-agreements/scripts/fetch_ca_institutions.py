"""All OpenAlex institutions with country_code:ca (id, name, type, ROR, lineage) -> results/ca_institutions.json"""
import json, os
from oa import get
out = []; cur = '*'
while cur:
    r = get('institutions', filter='country_code:ca', select='id,display_name,type,ror,lineage,works_count', per_page=200, cursor=cur)
    out += r['results']; cur = r['meta'].get('next_cursor')
    if not r['results']: break
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'ca_institutions.json'), 'w'))
print(len(out))
