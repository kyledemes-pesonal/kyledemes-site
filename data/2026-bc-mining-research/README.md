# Could BC become a global centre for mining research? Data and scripts

The numbers and charts behind the field note on BC's mining research. All counts come from the [OpenAlex API](https://docs.openalex.org) (CC0), pulled on 6 December 2026. Policy facts (the 2026 mandate letters, the 2018 task force, BCIT, the WIPO paper) are linked in the note itself. `MANIFEST.md` maps every number and chart to its script and file.

## Check it yourself

These links run in a browser with no key. OpenAlex updates daily, so a later click will differ a little.

| What | Value on 6 Dec 2026 | Link |
| --- | --- | --- |
| Part P: articles 2016 to 2025 whose primary topic is one of the 14 mining topics | 115,486 | [api.openalex.org](https://api.openalex.org/works?filter=primary_topic.id:T12157|T13065|T13772|T13941|T13619|T14392|T13857|T14091|T12282|T11401|T11073|T12865|T11923|T11933,type:article,publication_year:2016-2025&per_page=1) |
| Part J: articles 2016 to 2025 in the 25 specialist journals | 27,243 | [api.openalex.org](https://api.openalex.org/works?filter=primary_location.source.id:S181849944|S143946080|S45356120|S4210203134|S4210182989|S30657385|S29724373|S48643595|S2765074323|S107251254|S4210219240|S2764755457|S72171858|S146233897|S110258470|S27960984|S183209598|S4210197456|S115542642|S4210180762|S206834481|S2764831130|S107246200|S4210178371|S2764551302,type:article,publication_year:2016-2025&per_page=1) |
| Part P, by country (Canada's rank among countries on the topic part alone) | Canada 3,298, sixth after China, Russia, Indonesia, Australia and the United States | [api.openalex.org](https://api.openalex.org/works?filter=primary_topic.id:T12157|T13065|T13772|T13941|T13619|T14392|T13857|T14091|T12282|T11401|T11073|T12865|T11923|T11933,type:article,publication_year:2016-2025&group_by=authorships.countries) |

The keyword parts (S: 169 phrases in the title or abstract; T: 64 terms in the title) are too long for a browser link; `scripts/kwdefs.py` builds them.

## Definitions

- **Articles**: OpenAlex `type:article`, publication years 2016 to 2025.
- **Mining research (U)**: an article that matches any of four parts. S: one of 169 mining-specific phrases in the title or abstract. T: one of 64 broader terms in the title. P: primary topic is one of 14 mining topics (`scripts/defs.py`, `CORE`). J: published in one of 25 specialist journals (`scripts/kwdefs.py`, `JOURNALS_V3`). The keyword parts leave out data, text and process mining, cryptocurrency mining, and battery and e-waste recycling (`kwdefs.EXCLUDE`).
- **Counting U**: OpenAlex can OR values inside one filter but not across filters, so the size of U is counted exactly by inclusion-exclusion over the 15 intersections of S, T, P and J (`scripts/union.py`). Lists of articles (BC, regions) are pulled part by part and deduplicated by work id.
- **Exact-phrase search**: S and T use `title_and_abstract.search.exact` and `title.search.exact`. Since about 3 December 2026 the ordinary `.search` matches word stems even inside quotes ("stoping" matches "stop", "tailings" matches "tail"), which roughly triples S. Use `.exact` to reproduce these numbers.
- **BC**: every institution OpenAlex places in British Columbia (`results/bc_institutions.json`), with their child institutions (`authorships.institutions.lineage`).
- **Regions** (figure 1): every institution OpenAlex places in the region (`geo.region`), counted the same way as BC. Articles shared by two regions count in both. Lima, Peru was on the list but OpenAlex places no institutions in a region of that name, so it is left out.
- **Areas** (figure 2): each area is a set of terms searched in the title and abstract inside U (`scripts/themes.py`). Areas overlap.
- **Focus**: BC's share of the world's articles in an area, divided by BC's share of all of U (0.52%). The range in figure 2 is an approximate 95% interval for BC's count (Poisson), divided the same way.
- **Highly cited**: `citation_normalized_percentile.is_in_top_10_percent`, articles 2016 to 2023. The world comparators are all of U and the part of U that lists at least one institution (`results/world_affiliated.json`), since every BC article lists one.
- **Companies**: institutions OpenAlex types as `company`. OpenAlex types some state-owned miners as government bodies or facilities, so the world rate is a rough guide.

## Precision checks

Random samples of titles from each part were read and marked mining (Y), not mining (N) or unsure (U): S 150 (`checks/labels_v3.tsv`, set S), T 150 (`checks/labels_T_2026-12-03.tsv`, current T definition), topic-only 105 and journal-only 89 (`checks/labels_union.tsv`). Results: S 85% (123 of 145 decided), T 86% (129 of 150), topic-only 75%, journal-only 71%.

## Run order

```
export OPENALEX_API_KEY=...         # optional; raises the rate limit
export OA_CACHE=../cache            # optional; keeps raw responses so a rerun works offline
cd scripts
python3 s1_bc_institutions.py       # Canadian and BC institutions -> results/ca_institutions.json (not shipped), bc_institutions.json
python3 s10_world_union.py          # world U: parts, by year, countries, companies, areas -> results/world_union.json (about 45 min)
python3 s14_world_affiliated.py     # world U with an institution, highly cited -> results/world_affiliated.json
python3 s13_partner_growth.py       # partner countries' own output -> results/partner_growth.json
python3 s11_bc_union.py             # every BC article in U -> works/bc_works_union.json (article level, not shipped)
python3 s12_regions_all.py          # 25 regions, every institution -> results/regions_all.json (about 1 hour)
python3 a1b_bc_collab_union.py      # who BC works with, highly cited -> results/bc_collab_union.json
python3 a3_opportunity_union.py     # areas and focus -> results/opportunity_union.json
python3 chart_data.py               # rows behind both figures -> results/chart_data.json
python3 post_numbers.py             # every number quoted in the note -> results/post_numbers.json
```

Python 3.9 or later, standard library only. `oa.py` is the API helper. The sampling scripts behind the precision checks are `k8_validate3.py`, `k10_union_samples.py` and `c3_sample_T.py`; `dcount.py` counts one part at a time.

## What's not here, and why

- `works/bc_works_union.json`: BC's articles with their full authorship records, which name people. Not published; `s11_bc_union.py` rebuilds it.
- The raw API responses (`OA_CACHE`). Rerunning against the live API will drift a little from day to day.
- `figures/` holds the published images, drawn from `results/chart_data.json`.
