"""World under the combined definition U (2000-2025): by year, by country, top-10% share (overall and by field),
company co-authorship, and the 17 areas (themes) by period. -> results/world_union.json (counts only)."""
from oa import get, count, group
from defs import *
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from union import *
from themes import THEMES, theme_filter
import json, collections
Y='publication_year:2016-2025'; C='publication_year:2016-2023'; TOP='citation_normalized_percentile.is_in_top_10_percent:true'
out={'parts_y10':parts(Y)}; print(out,flush=True)
out['by_year']=ugroup('publication_year:2000-2025','publication_year')
out['affiliated_y10']=ucount(f'{Y},institutions_distinct_count:>0')
out['countries_y10']=ugroup(Y,'authorships.countries')
out['c']=ucount(C); out['c_top']=ucount(f'{C},{TOP}')
out['company_y10']=ucount(f'{Y},authorships.institutions.type:company')
# field mix for the top-10% comparison: articles 2016-2023 and those in the top 10%, by primary field
out['c_by_field']=ugroup(C,'primary_topic.field.id'); out['c_top_by_field']=ugroup(f'{C},{TOP}','primary_topic.field.id')
json.dump(out,open('../results/world_union.json','w'),indent=1)
print('world U',out['parts_y10']['U'],'top10',out['c_top']/out['c'],flush=True)
th={}
for t in THEMES:
    yr=ugroup(f'publication_year:2016-2025,{theme_filter(t)}','publication_year')
    th[t]={'p1':sum(v for k,v in yr.items() if k<='2020'),'p2':sum(v for k,v in yr.items() if k>='2021')}
    print(t,th[t],flush=True)
out['themes']=th
json.dump(out,open('../results/world_union.json','w'),indent=1)
