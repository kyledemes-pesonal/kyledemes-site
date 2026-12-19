# Names of the OpenAlex topics, subfields and fields behind each capability area (defs.AREAS), for the README table.
import json
from oa import get
from defs import AREAS
KIND = {'primary_topic.id': 'topics', 'primary_topic.subfield.id': 'subfields', 'primary_topic.field.id': 'fields'}
out = {}
for slug, label, f in AREAS:
    if not f:
        continue
    field, ids = f.split(':')
    out[slug] = {'label': label, 'filter': f, 'entities': [[i, get(f'/{KIND[field]}/{i}')['display_name']] for i in ids.split('|')]}
    print(slug, out[slug]['entities'])
json.dump(out, open('../results/area_names.json', 'w'), indent=1)
