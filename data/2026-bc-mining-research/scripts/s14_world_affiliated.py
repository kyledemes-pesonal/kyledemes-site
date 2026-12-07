"""Like-for-like comparators for BC (whose articles all list an institution): world mining research (U) 2016-2023 that
lists at least one institution, its top-10% cited share overall and by primary field. -> results/world_affiliated.json"""
from union import ucount, ugroup
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
C = 'publication_year:2016-2023,institutions_distinct_count:>0'
TOP = 'citation_normalized_percentile.is_in_top_10_percent:true'
out = {'c': ucount(C), 'c_top': ucount(f'{C},{TOP}'),
       'c_by_field': ugroup(C, 'primary_topic.field.id'), 'c_top_by_field': ugroup(f'{C},{TOP}', 'primary_topic.field.id')}
json.dump(out, open('../results/world_affiliated.json', 'w'), indent=1)
print('affiliated top10', out['c_top'], '/', out['c'], round(out['c_top'] / out['c'], 4))
