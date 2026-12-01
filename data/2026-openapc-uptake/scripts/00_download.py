"""Download the OpenAPC files at a pinned commit and the ECB's annual average exchange rates into cache/."""
import urllib.request
from common import cache, OPENAPC_COMMIT

BASE = f'https://raw.githubusercontent.com/OpenAPC/openapc-de/{OPENAPC_COMMIT}/data/'
FILES = {'apc_de.csv': 'apc_de.csv', 'transformative_agreements/transformative_agreements.csv': 'ta.csv',
         'transformative_agreements/contracts.csv': 'contracts.csv', 'institutions.csv': 'institutions.csv',
         'yorku/york-university.csv': 'york-university.csv'}
for src, dst in FILES.items():
    urllib.request.urlretrieve(BASE + src, cache(dst))
    print('got', dst)
# every currency against the euro, annual averages (units of currency per euro)
urllib.request.urlretrieve('https://data-api.ecb.europa.eu/service/data/EXR/A..EUR.SP00.A?format=csvdata&startPeriod=2005',
                           cache('ecb_annual_rates.csv'))
print('got ecb_annual_rates.csv')
