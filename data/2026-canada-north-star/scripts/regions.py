# Country lists for the regions Global Affairs Canada uses for trade (Office of the Chief Economist, 2025 update, Fig. 8).
# Every country belongs to exactly one region. The US is the US alone (Puerto Rico and the US Virgin Islands sit in
# Latin America & Caribbean). Antarctica is left out.
from defs import AFRICA, LATAM
EUROPE_CA = ('AL AD AT BY BE BA BG HR CY CZ DK EE FO FI FR DE GI GR GL HU IS IE IT XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SE CH UA GB VA '
             'AX GG JE IM SJ AM AZ GE KZ KG TJ TM UZ TR').split()
MIDEAST = 'AE SA QA KW BH OM IL PS JO LB SY IQ IR YE'.split()
AFR = list(AFRICA) + ['RE', 'YT', 'SH']
LAC = LATAM + 'PR AW CW BM KY VG TC AI MS GF GP MQ BQ FK SX VI'.split()
INDOPAC = ('AF AS AU BD BN BT CK CN FJ FM GU HK ID IN JP KH KI KP KR LA LK MM MN MO MV MY NC NP NZ PF PG PH PK PW SG TH '
           'TL TO TV TW VN VU WS MH NR NU WF NF').split()
REG = {'US': ['US'], 'Europe & Central Asia': EUROPE_CA, 'Indo-Pacific': INDOPAC, 'Latin America & Caribbean': LAC,
       'Africa': AFR, 'Middle East': MIDEAST}
EXPORTS_2025 = {'US': 72.5, 'Europe & Central Asia': 12.4, 'Indo-Pacific': 10.7, 'Latin America & Caribbean': 2.7,
                'Africa': 0.9, 'Middle East': 0.8}  # GAC Chief Economist 2025 update, Fig. 8 (customs basis)
_all = [c for cs in REG.values() for c in cs]
assert len(_all) == len(set(_all)), 'a country is in two regions'
