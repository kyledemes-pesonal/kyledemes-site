# Who pays for open access publishing in Canada? Data and scripts

The numbers and charts behind the post [Who pays for open access publishing in Canada?](https://kyledemes.com/notes/2026/who-pays-for-open-access-publishing-in-canada/). Article counts and APC prices come from the [OpenAlex API](https://docs.openalex.org) (CC0), pulled on 18 December 2026. Federal grant amounts come from the funders' own pages, linked in the post; the SSHRC award list is typed into `scripts/sshrc_asj_2025_recipients.csv`, and NSERC's come from its open awards data. `MANIFEST.md` maps every number and chart in the post to its script and file.

## Definitions

- **Canadian-authored articles**: OpenAlex `type:article|review`, `publication_year:2024`, with at least one author at a Canadian institution (`authorships.countries:CA`): 116,750 works.
- **Fields**: the OpenAlex domain of each work's main topic (`primary_topic.domain.id`). Social sciences and humanities = 2 (Social Sciences, which includes the arts and humanities); science and engineering = 1 (Life Sciences) plus 3 (Physical Sciences); health = 4 (Health Sciences). 182 works with no topic are left out of the field figures.
- **Canadian-based journal**: the journal's OpenAlex record lists Canada as its country (`primary_location.source.country_code:CA`, source type journal). One source is left out: *Cahiers francophones de soins palliatifs*, whose back issues (volumes 1 to 17) were dated 2024 in OpenAlex (255 works on a 10 December pull; 14 still dated 2024 on 18 December). `spike_scan.py` lists sources with this kind of jump for a manual look.
- **Who publishes (charts 1 to 3)**: the publisher at the top of each journal's OpenAlex host lineage, grouped in `analyze.py` (`GROUPS`, `MULTI`, `FED_IDS`). Érudit articles are counted by Érudit's DOI prefix, 10.7202, because OpenAlex lists most Érudit journals under their own society or university. "Other or not recorded" is no publisher in OpenAlex, or a Canada-registered host with at least 50 articles in 2024 of which fewer than 10% are Canadian-authored.
- **Canadian corresponding author**: any authorship flagged `is_corresponding` whose countries include Canada, or a corresponding institution in Canada: 70,960 of the 116,750 works.
- **APCs**: OpenAlex list prices (`apc_list.value_usd`) for gold and hybrid articles with a Canadian corresponding author (39,130 articles), converted at 1.38 CAD per USD, close to the Bank of Canada's 2024 average (about 1.37). An article with a corresponding author abroad as well is counted in full. Three adjustments, made in `load_works()` in `analyze.py` and counted in `results.json` `2024.apc_adjustments_cc`:
  - where the journal lists its price in Canadian dollars, that price is used rather than OpenAlex's USD conversion (210 articles);
  - OpenAlex has no price for CSP's hybrid articles, so they are priced at CSP's 2026 list prices for Canadian authors (`CSP_APC_CAD`; 309 articles, $0.93M);
  - OpenAlex puts CMAJ's APC on every CMAJ item, but CMAJ charges it only on research papers. Only English items whose titles name a study design (`CMAJ_RESEARCH`) keep the price; commentaries, practice pieces and the French translations CMAJ publishes as separate records are set to zero (251 items; titles in `results/cmaj_titles_2024.json`).
- **Where APC money goes (chart 6)**: each journal counts under the first country OpenAlex lists for its top-level publisher, normally its head office (`apc_destination.py`). Three publishers are set by hand: Wiley to the US (OpenAlex lists the UK and Australia), the Canadian Institute of Forestry to Canada and Walter de Gruyter to Germany (no country in OpenAlex).
- **CSP options (chart 7)**: OpenAlex articles, reviews and letters (not paratext) in the 22 journals CSP published throughout 2025 (`csp_options.py`). The *Journal of Psychiatry and Neuroscience*, which CSP took over in September 2025, and CSP's three journals launched in 2025 are left out. Costs use CSP's 2026 list prices and its published average cost of $3,600 an article. "Tri-agency-funded" means OpenAlex credits CIHR, NSERC or SSHRC (funder IDs in `TRI`); articles crediting a federal department, or with an author at one, are added only in the wider figure of $1.27M on the chart's notes line (`covered_paid_list_apc_cad`). "Mostly Canadian" means more than half of a journal's 2025 articles have an author at a Canadian institution.

## Check it yourself

These links run in a browser with no key (the API allows a small number of keyless calls a day). Counts move a little as OpenAlex updates.

- Canadian-authored articles and reviews, 2024 (116,750): [api.openalex.org/works?filter=type:article|review,authorships.countries:CA,publication_year:2024](https://api.openalex.org/works?filter=type:article|review,authorships.countries:CA,publication_year:2024)
- The same, by field: [group_by=primary_topic.domain.id](https://api.openalex.org/works?filter=type:article|review,authorships.countries:CA,publication_year:2024&group_by=primary_topic.domain.id)
- The same, in Canadian-based journals (8,993, including the back-file journal): [primary_location.source.country_code:CA, source type journal](https://api.openalex.org/works?filter=type:article|review,authorships.countries:CA,publication_year:2024,primary_location.source.country_code:CA,primary_location.source.type:journal)
- In Canadian-based journals, by field: [group_by=primary_topic.domain.id](https://api.openalex.org/works?filter=type:article|review,authorships.countries:CA,publication_year:2024,primary_location.source.country_code:CA,primary_location.source.type:journal&group_by=primary_topic.domain.id)
- Canadian-authored Érudit articles, 2024 (1,323): [doi_starts_with:10.7202](https://api.openalex.org/works?filter=type:article|review,authorships.countries:CA,publication_year:2024,doi_starts_with:10.7202)
- CSP's 22 journals in 2025 (2,096): the `check_url` in `results/csp_options.json`

`results/urls.txt` lists a keyless URL for every count `api_counts.py` checks, and `results/results.json` `_validation` compares each with the paged records.

## Run order

```
export OPENALEX_API_KEY=...          # required; free from https://openalex.org/settings/api
cd scripts
./run_all.sh                         # or run the steps below one by one
python3 fetch_ca_sources.py          # every source with country_code CA
python3 fetch_ca_works.py 2024 2025  # every Canadian-authored article and review (about 240,000 records)
python3 fetch_by_filter.py ...       # articles in Canadian-based journals, CSP and Érudit (filters in run_all.sh)
python3 fetch_cmaj_titles.py 2024    # CMAJ titles, for the CMAJ price rule
python3 api_counts.py                # the API's own counts, for validation; writes urls.txt
python3 spike_scan.py                # journals whose 2024 count looks inflated by back issues
python3 analyze.py                   # charts 1 to 3, APC totals, Canadian-based shares -> results.json, tables.md
python3 apc_destination.py           # chart 6: APC money by publisher country -> apc_destination.json
python3 csp_options.py               # chart 7: the CSP options -> csp_options.json
python3 sshrc_asj.py                 # SSHRC journal grants -> sshrc_asj.json (no API calls)
python3 society_journals_check.py    # caveat: Canadian society journals OpenAlex lists elsewhere (no API calls)
python3 nserc_publication_grants.py  # NSERC journal grants; needs NSERC's yearly CSVs in data/nserc/ (no API calls)
python3 post_numbers.py              # every OpenAlex number in the post, recomputed -> post_numbers.json
```

Python 3.9 or later, standard library only. `oax.py` is the shared API helper; it reads the key from the environment and never writes it out. The fetches make a few thousand API calls and save about 330 MB of raw records in `scripts/data/`. Outputs are written next to the scripts; the copies published here are in `results/`. OpenAlex updates daily, so a later run will differ a little.

## What's not here, and why

- `scripts/data/`: the raw records (about 330 MB). `run_all.sh` rebuilds them from the API.
- NSERC's yearly award files: they name individual award holders. `nserc_publication_grants.py` keeps only yearly counts and totals; download the files from [NSERC's open awards data](https://open.canada.ca/data/en/dataset/c1b0f627-8c29-427c-ab73-33968ad9176e) to re-run it. The published `results/nserc_publication_grants.json` covers fiscal years 1991 to 1996; later years were checked the same way and have no publication or journal program.
- The charts were drawn as Claude Docs chart widgets from the rows in `results/post_numbers.json`; `figures/` holds the published images.
