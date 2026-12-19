# How research supports Canada's new foreign policy: data and scripts

The numbers and charts behind the post [How research supports Canada's new foreign policy](https://kyledemes.com/notes/2026/research-and-canadas-new-foreign-policy/). All research counts come from the [OpenAlex API](https://docs.openalex.org) (CC0), pulled on 18 December 2026. Export shares come from Global Affairs Canada, Office of the Chief Economist, [Highlights of Canada's merchandise trade performance, 2025 Update](https://international.canada.ca/en/global-affairs/corporate/reports/chief-economist/annual/2025) (Fig. 8, Statistics Canada data, customs basis), typed into `scripts/regions.py`. `MANIFEST.md` maps every number and chart in the post to its script and file.

## Definitions

- **Articles**: OpenAlex `type:article`, counted by publication year, with at least one Canadian institution (`institutions.country_code:CA`) unless the post says otherwise.
- **Whole counting**: an article counts for every country on it. China means mainland China (`CN`); Hong Kong, Macao and Taiwan have their own codes in OpenAlex.
- **Internationally co-authored**: at least one co-author from another country (`countries_distinct_count:>1`).
- **Regions** (Diversifying, charts 1 and 2): the regions Global Affairs Canada uses in its trade reporting, listed in `scripts/regions.py`. Every country belongs to one region: the US (alone), Europe and Central Asia (including the UK, Russia, Türkiye and the Caucasus), the Indo-Pacific (including China, India, Japan, Australia and Southeast Asia), Latin America and the Caribbean, Africa, and the Middle East. A paper counts for every region with a co-author on it, so the shares add up to more than 100%. `fractional_regions.py` splits each paper evenly across its partner countries instead, so shares add up to 100%.
- **Partner groups** (shares of all Canadian articles): `REGIONS` in `scripts/defs.py`, including the EU 27, India, the Gulf states (UAE, Saudi Arabia, Qatar, Kuwait, Bahrain, Oman), ASEAN and Africa.
- **US, China and other countries** (Capabilities, chart 3): for Canadian articles from 2021 to 2025 with a co-author abroad, the share with a US co-author, the share with a Chinese co-author, and the share with a co-author from any country other than Canada, the US and China. "No US or Chinese co-author" means every foreign co-author is from another country. A sensitivity version counts Hong Kong and Macao with China.
- **Funders**: matched by OpenAlex funder ID in `scripts/pull_funders.py`: Global Affairs Canada (F4320325254), IDRC (F4320319949), Grand Challenges Canada (F4320322921), the Canadian International Development Agency (F4320312108), and Horizon Europe and its parts (20 IDs).

## Capability areas

Each article's main OpenAlex topic (`primary_topic`) decides its area. The areas overlap a little: battery-management papers sit in both batteries and transportation. Topic, subfield and field IDs as of December 2026; the same list is `AREAS` in `scripts/defs.py`, and `results/area_names.json` holds the names as OpenAlex returns them.

| Area | OpenAlex definition | IDs |
| --- | --- | --- |
| AI (incl. computer vision) | Subfields Artificial Intelligence; Computer Vision and Pattern Recognition | subfields 1702, 1707 |
| Quantum | Topics Quantum Information and Cryptography; Quantum Computing Algorithms and Architecture; Quantum optics and atomic interactions | T10020, T10682, T11414 |
| Semiconductors | Topics Semiconductor materials and interfaces; Semiconductor materials and devices; GaN-based semiconductor devices and materials; Silicon Carbide Semiconductor Technologies; Advanced Semiconductor Detectors and Materials; Semiconductor Quantum Structures and Devices | T11853, T10472, T10099, T10361, T11637, T10022 |
| Telecom and networks | Subfield Computer Networks and Communications | subfield 1705 |
| Space and satellite navigation | Topics Satellite Communication Systems; Space Satellite Systems and Control; Spacecraft Dynamics and Control; Spacecraft Design and Technology; Space Exploration and Technology; GNSS positioning and interference | T12042, T11701, T11082, T12449, T14214, T10655 |
| Critical minerals (mining, processing, geochemistry) | Topics Extraction and Separation Processes; Minerals Flotation and Separation Techniques; Mineral Processing and Grinding; Mining and Resource Management; Mining Techniques and Economics; Geomechanics and Mining Engineering; Geochemistry and Geologic Mapping; Geochemistry and Elemental Analysis | T11091, T11401, T12282, T11933, T13065, T13772, T12157, T11740 |
| Batteries | Topics Lithium- and Sodium-Ion Battery Electrodes; Solid Electrolytes, Lithium-Metal and Lithium-Sulfur Batteries; Battery Modeling and Management | T10018, T10281, T10663 |
| Defence and security studies | Topics Military and Defense Studies; Defense, Military, and Policy Studies; European and Russian Geopolitical Military Strategies; Nuclear Issues and Defense; Military Weapons and Equipment; Military Command and Control and Network-Centric Warfare | T14086, T12825, T13369, T13120, T14423, T12888 |
| Energy (conventional, nuclear, renewable) | Subfields Energy Engineering and Power Technology; Fuel Technology; Nuclear Energy and Engineering; Renewable Energy, Sustainability and the Environment | subfields 2102, 2103, 2104, 2105 |
| Transportation | Subfields Transportation; Automotive Engineering | subfields 3313, 2203 |
| Pharmacology and pharmaceutics | Field Pharmacology, Toxicology and Pharmaceutics | field 30 |
| Biotechnology | Subfield Biotechnology | subfield 1305 |
| Food security and agri-food | Subfields Agronomy and Crop Science; Food Science | subfields 1102, 1106 |
| Payments and fintech | Topics FinTech, Crowdfunding, Digital Finance; Blockchain Technology Applications and Security | T11995, T10270 |

## Run order

```
export OPENALEX_API_KEY=...          # optional; raises the rate limit
cd scripts
python3 pull_partners.py             # Canadian articles by year, 2010-2025: total, international, partner groups, every co-author country
python3 pull_region_papers.py        # share of international articles with a co-author in each trade region, 2010-2025
python3 fractional_regions.py        # the same shares with each paper split evenly across its partner countries (2010, 2025)
python3 intl_share_peers.py          # share of each large research country's 2025 articles with a co-author abroad
python3 pull_funders.py              # articles crediting GAC, IDRC, Grand Challenges Canada, CIDA; Horizon Europe on Canadian articles
python3 he_peers.py                  # Horizon Europe credits per 1,000 articles, Canada and the US, 2021 and 2025
python3 megapartners.py              # US, China and other countries in each capability area, by year
python3 world_share_and_overlap.py   # China's share of world battery and energy articles; the batteries-transportation overlap
python3 area_names.py                # names of the topics and subfields behind each area
python3 chart_rows.py                # rows behind the three charts (no API calls)
python3 post_numbers.py              # every OpenAlex number in the post, recomputed (no API calls)
```

Python 3.9 or later, standard library only. `oa.py` is the shared API helper, `defs.py` holds the definitions and `regions.py` the trade regions and export shares. The pulls make about 500 API calls in all. OpenAlex updates daily, so a later run will differ a little.

## What's not here, and why

- `cache/`: `oa.py` saves every raw API response there, so a re-run doesn't repeat calls. It is about 33 MB and is not published.
- The charts were drawn as Claude Docs chart widgets from the rows in `results/chart_rows.json`; `figures/` holds the published images.
- The *Research Policy* study discussed in the Autonomy section was not re-run here; the post compares its published findings with the policy text.

## What's in `results/`

| File | What it holds |
| --- | --- |
| `partners.json` | Canadian articles by year (2010-2025): total, with a co-author abroad, with a co-author in each partner group, and by co-author country |
| `region_papers.json` | International and all Canadian articles by year; for each trade region, articles with a co-author there and their share of international articles; 2025 export shares |
| `fractional_regions.json` | Region shares of international articles with each paper split evenly across its partner countries, 2010 and 2025 |
| `intl_share_peers.json` | 2025 articles and the share with a co-author abroad for 16 large research countries |
| `funders.json` | GAC, IDRC, Grand Challenges Canada and CIDA: articles by year, 2016-2025 totals, with a Canadian institution, with African or Latin American co-authors, open access, top countries, fields and topics; Horizon Europe on Canadian articles by year |
| `he_peers.json` | Horizon Europe credits, articles and credits per 1,000 articles, Canada and the US, 2021 and 2025 |
| `megapartners.json` | For all research and each capability area, by year (2010-2025): international articles, with a US co-author, a Chinese one, a co-author from another country, none from the US or China, and the Hong Kong and Macao sensitivity |
| `world_share_and_overlap.json` | China's share of the world's battery and energy articles, 2021-2025; Canadian articles in both batteries and transportation |
| `area_names.json` | OpenAlex names of the topics, subfields and field behind each capability area |
| `chart_rows.json` | The rows drawn in charts 1, 2 and 3 |
| `post_numbers.json` | Every OpenAlex number in the post, recomputed by `post_numbers.py` |

## Check the headline numbers in a browser

Each link opens live results; the numbers in brackets are what they returned on 18 December.

- [Canadian articles in 2025, grouped by co-author country](https://api.openalex.org/works?filter=type:article,publication_year:2025,institutions.country_code:CA&group_by=institutions.country_code) (109,228; US 26,582)
- [Canadian articles in 2025 with a co-author abroad](https://api.openalex.org/works?filter=type:article,publication_year:2025,institutions.country_code:CA,countries_distinct_count:%3E1) (62,611; so a US co-author is on 26,582 of 62,611, or 42%)
- [Canadian space and satellite navigation articles, 2021 to 2025, with a co-author abroad](https://api.openalex.org/works?filter=type:article,publication_year:2021-2025,institutions.country_code:CA,primary_topic.id:T12042%7CT11701%7CT11082%7CT12449%7CT14214%7CT10655,countries_distinct_count:%3E1) (441) and [those with a Chinese co-author](https://api.openalex.org/works?filter=type:article,publication_year:2021-2025,institutions.country_code:CA,primary_topic.id:T12042%7CT11701%7CT11082%7CT12449%7CT14214%7CT10655,institutions.country_code:CN) (289, or 66%)
- [Articles crediting Global Affairs Canada, 2016 to 2025](https://api.openalex.org/works?filter=type:article,funders.id:F4320325254,publication_year:2016-2025) (1,496)

## Reproduction check (18 December 2026)

The published scripts were run again, in the order above, into an empty `results/` with the saved API responses. Every results file came out identical, and no new API calls were needed.

## Known limits

- Capability areas come from each article's main OpenAlex topic, which is assigned by a model and can be wrong for single papers. The topics are a slice of each capability, not an official definition.
- Whole counting means big consortia count for every country on them. `fractional_regions.py` gives the split-evenly version for the regions; its bins for papers with 11 or more countries use the bin's average size, so those are approximate.
- Funder credits come from acknowledgements, which OpenAlex captures more fully for recent papers and those with full text.
- Export shares are goods only, on a customs basis; services trade is left out.
