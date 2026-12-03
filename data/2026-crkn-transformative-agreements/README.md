# CRKN's open access deals and Canadian publishing: data and scripts

The numbers and charts behind the field note on CRKN's read-and-publish deals. All counts come from the [OpenAlex API](https://docs.openalex.org) (CC0), pulled on 1 December 2026. Deal dates and which universities took part come from CRKN's licences and news releases and from university library pages. `MANIFEST.md` maps every number and chart to its script and file.

## Check it yourself

These links run in a browser with no key. OpenAlex updates daily, so a later click will differ a little. OpenAlex has no filter for "corresponding author in Canada", so the open access links use one university (University of Toronto, `I185261750`) as the corresponding institution. The links also keep imprints the analysis leaves out (Hindawi under Wiley; Cell Press and The Lancet under Elsevier), so expect small differences from the post.

| What | Value on 1 Dec 2026 | Link |
| --- | --- | --- |
| Articles and reviews with at least one Canadian author, 2014 to 2025 | 1,266,620 | [api.openalex.org](https://api.openalex.org/works?filter=authorships.countries:ca,type:article|review,publication_year:2014-2025&per_page=1) |
| Wiley subscription journals, University of Toronto corresponding: share hybrid OA, 2022 (year before the deal) | 102 of 684 (14.9%) | [2022](https://api.openalex.org/works?filter=type:article|review,publication_year:2022,primary_location.source.host_organization_lineage:P4310320595,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I185261750&group_by=oa_status) |
| Same, 2024 | 533 of 667 (79.9%) | [2024](https://api.openalex.org/works?filter=type:article|review,publication_year:2024,primary_location.source.host_organization_lineage:P4310320595,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I185261750&group_by=oa_status) |
| Elsevier, same, 2023 and 2025 | 10.6%, 52.2% | [2023](https://api.openalex.org/works?filter=type:article|review,publication_year:2023,primary_location.source.host_organization_lineage:P4310320990,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I185261750&group_by=oa_status), [2025](https://api.openalex.org/works?filter=type:article|review,publication_year:2025,primary_location.source.host_organization_lineage:P4310320990,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I185261750&group_by=oa_status) |
| Springer Nature (no CRKN deal), same, 2022 and 2025 | 11.7%, 17.3% | [2022](https://api.openalex.org/works?filter=type:article|review,publication_year:2022,primary_location.source.host_organization_lineage:P4310319965,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I185261750&group_by=oa_status), [2025](https://api.openalex.org/works?filter=type:article|review,publication_year:2025,primary_location.source.host_organization_lineage:P4310319965,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I185261750&group_by=oa_status) |
| Memorial University (never in Wiley's deal), Wiley subscription journals, 2023 to 2025: share hybrid OA | 36 of 176 (20.5%) | [api.openalex.org](https://api.openalex.org/works?filter=type:article|review,publication_year:2023-2025,primary_location.source.host_organization_lineage:P4310320595,primary_location.source.type:journal,primary_location.source.is_oa:false,primary_location.source.is_in_doaj:false,corresponding_institution_ids:I130438778&group_by=oa_status) |
| Wiley articles and reviews with a Canadian author, by year, 2019 to 2025 | 9,864; 10,470; 10,335; 9,531; 9,155; 9,753; 11,244 | [api.openalex.org](https://api.openalex.org/works?filter=authorships.countries:ca,type:article|review,publication_year:2019-2025,primary_location.source.host_organization_lineage:P4310320595&group_by=publication_year) |

## Definitions

- **Papers**: OpenAlex `type:article` or `type:review` with at least one author at an institution in Canada (`authorships.countries:ca`), by publication year, 2014 to 2025. 2026 is downloaded but left out of every test and chart because the year isn't over.
- **Canadian institution**: any of the 6,200 institutions OpenAlex places in Canada (`results/ca_institutions.json`).
- **Canadian-led paper** (questions 1, 2 and 4): at least one corresponding institution is Canadian. That is the author a deal can pay for, if their university takes part.
- **Corresponding author in Canada** (question 3): every corresponding institution is Canadian; "abroad" means none is. Papers with corresponding institutions in both (about 1 in 6 international papers) are left out; `corr_robust.py` shows other ways of counting them. Papers with 3 or more corresponding authors are set aside everywhere, as possible old "every author is corresponding" flags.
- **Subscription journal**: a journal not flagged fully open access and not in DOAJ (flags as of the pull, applied to all years). **Published open** = OpenAlex `oa_status` hybrid.
- **International paper**: authors from 2 or more countries.
- **Publishers**: matched on the journal's host organization lineage. Imprints the CRKN deals don't cover are counted as other publishers: Mary Ann Liebert (SAGE), Hindawi (Wiley), Cell Press and KeAi (Elsevier), and The Lancet journals (`scripts/defs.py`). The same imprints are taken out of the US comparison in question 2.
- **Deal start years**: SAGE 2021, IOP 2022 (from 15 Dec 2021), Cambridge 2022, Wiley 2023, Elsevier 2024, Oxford 2024, RSC 2025 (`scripts/defs.py`).
- **Publishers without a deal** (question 3): Springer Nature, Taylor & Francis and ACS, the publishers without a CRKN read-and-publish deal whose corresponding author is recorded on at least 80% of these papers in every year (`corr_robust.json`, `coverage_by_year`). Taylor & Francis and ACS give CRKN members small fee discounts.
- **Universities outside a deal** (question 4): Memorial (Wiley, 2023 to 2025), Saskatchewan (Wiley, 2023 to 2024), Polytechnique Montréal (SAGE, 2021 to 2025), Laval (IOP, 2022 to 2025), Sherbrooke and Regina (Cambridge, 2022 to 2024). Research institutes count toward their university, and each paper counts once per university.

## Run order

```
export OPENALEX_API_KEY=...          # optional; raises the rate limit
cd scripts
python3 fetch_ca_institutions.py     # Canadian institutions -> results/ca_institutions.json
python3 fetch_ca_works.py 2014 2026  # every Canadian-coauthored article and review -> works/ (about 1 hour; not published)
python3 fetch_publisher_counts.py    # papers per publisher and year, by country -> results/publisher_counts.json
python3 fetch_imprint_counts.py      # the left-out imprints, US and Canada -> results/imprint_counts.json
python3 agg.py                       # works/ -> results/agg_journal.json, results/agg_inst.json
python3 first_look.py                # publisher x year overview -> results/first_look.csv
python3 uptake.py                    # question 1 -> results/uptake.json
python3 did_where.py                 # question 2 test -> results/did_where.json
python3 did_corr.py                  # question 3 -> results/did_corr.json
python3 corr_robust.py               # question 3 checks -> results/corr_robust.json
python3 event_corr.py                # question 3 year by year (not used in the post) -> results/event_corr.json
python3 chart_data.py                # rows behind the four charts -> results/chart_data.json
```

Python 3.9 or later, standard library only. `oa.py` is the API helper and `defs.py` holds the definitions. To skip the download, unzip `results/agg_journal.json.gz` (`gunzip -k results/agg_journal.json.gz`) and start at `uptake.py`; every later step reproduces the shipped files exactly.

## What's not here, and why

- `works/`: the downloaded records (one line per paper, with OpenAlex work and institution ids). About 900 MB; not published. `fetch_ca_works.py` rebuilds it.
- `results/agg_journal.json.gz` is the journal-level aggregate every analysis reads (publisher, journal id, year, corresponding group, international, subscription journal, counts).
- The charts were drawn from `results/chart_data.json`; `figures/` holds the published images.
