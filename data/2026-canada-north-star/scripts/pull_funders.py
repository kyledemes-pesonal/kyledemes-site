# International assistance + Europe: research credited to GAC, IDRC, Grand Challenges Canada; Horizon Europe on Canadian papers
import json
from oa import count, group
from defs import ART, AFRICA, LATAM, ASEAN
F = {'GAC': 'F4320325254', 'IDRC': 'F4320319949', 'GCC': 'F4320322921', 'CIDA': 'F4320312108'}
HE = ('F4320334322|F4320338453|F4320338438|F4320338448|F4320337998|F4320338440|F4320338445|F4320338444|F4320338452|F4320338439|'
      'F4320337995|F4320338451|F4320338446|F4320337994|F4320338450|F4320337996|F4320338441|F4320338449|F4320338442|F4320338447')  # Horizon Europe and its parts
out = {}
for k, fid in F.items():
    b = f'{ART},funders.id:{fid}'
    r = {'by_year': {g['key']: g['count'] for g in group(b, 'publication_year')}}
    b5 = b + ',publication_year:2016-2025'
    r['n_2016_2025'] = count(b5)
    r['with_ca'] = count(b5 + ',institutions.country_code:CA')
    r['africa'] = count(b5 + ',institutions.country_code:' + '|'.join(AFRICA))
    r['latam'] = count(b5 + ',institutions.country_code:' + '|'.join(LATAM))
    r['oa'] = count(b5 + ',is_oa:true')
    r['countries'] = [(g['key_display_name'], g['count']) for g in group(b5, 'institutions.country_code')[:15]]
    r['fields'] = [(g['key_display_name'], g['count']) for g in group(b5, 'primary_topic.field.id')[:8]]
    r['topics'] = [(g['key_display_name'], g['count']) for g in group(b5, 'primary_topic.id')[:12]]
    out[k] = r
    print(k, 'total 2016-25', r['n_2016_2025'], 'with CA', r['with_ca'], 'Africa', r['africa'], 'LatAm', r['latam'], 'OA', r['oa'])
    print('   years', {y: n for y, n in sorted(r['by_year'].items()) if '2015' <= y <= '2025'})
    print('   countries', r['countries'][:10]); print('   fields', r['fields'][:6]); print('   topics', r['topics'][:8])
he = {}
for y in range(2019, 2026):
    b = f'{ART},publication_year:{y},institutions.country_code:CA'
    he[y] = {'horizon_europe': count(b + ',funders.id:' + HE), 'eu_any_EC': count(b + ',funders.id:F4320320300'), 'ca': count(b)}
print('Horizon Europe credited on Canadian articles', he)
out['horizon_europe_on_ca'] = he
json.dump(out, open('../results/funders.json', 'w'), indent=1)
