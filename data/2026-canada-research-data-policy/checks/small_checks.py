"""Four one-off checks quoted in the post, straight from the OpenAlex API (writes small_checks.json here):
MDPI's share of Canada's 2021 jump in data statements; how much of NIH-funded papers have full text in OpenAlex by year;
how many FRDR datasets carry author affiliations; how many Borealis works OpenAlex holds."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from q import BASE, count, group, by_year
from s1_panel_v3 import MEASURES, FUNDERS
X = dict(include_xpac='true')   # most datasets (DataCite records) are in OpenAlex's expansion pack
out = {}
das = {}
for y in (2020, 2021):
    f = BASE + f',has_fulltext:true,institutions.country_code:CA,publication_year:{y}'
    das[y] = {'all_das': count(f + ',' + MEASURES['das']),
              'mdpi': {m: dict((k.split('/')[-1], c) for k, _, c in group(f + (',' + MEASURES['das'] if m == 'das' else ''), 'primary_location.source.host_organization_lineage')).get('P4310310987', 0) for m in ('n', 'das')}}
out['das_mdpi'] = das
nih = FUNDERS['NIH']
out['nih_fulltext_share'] = {y: round(100 * by_year(BASE + ',has_fulltext:true,funders.id:' + nih + f',publication_year:{y}').get(y, 0) /
                                      by_year(BASE + ',funders.id:' + nih + f',publication_year:{y}')[y], 1) for y in (2021, 2022, 2023, 2025)}
S = 'locations.source.id:S7407050854,type:dataset'
out['frdr_datasets'] = {'total': count(S, **X), 'with_institution': count(S + ',institutions.id:!null', **X)}
out['borealis_works'] = {'total': count('locations.source.id:S7407052304', **X), 'with_institution': count('locations.source.id:S7407052304,institutions.id:!null', **X)}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'small_checks.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
