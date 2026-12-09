# Manifest: which script makes which number

Every number and chart in the note, the script that makes it, and the file and field it lands in. Files are in `results/` unless another folder is named. Percentages in the note are rounded from these files. Where a number is pooled over rows, the pooling is citation-weighted: Σ(`citations` × `pct`) / Σ `citations`.

"7 Dec" files are from before OpenAlex changed how it matches cited grant DOIs to grant records; "8 Dec" files (`*_20261208.csv`) are from after it.

## Short version

| Number | Script | File and field |
| --- | --- | --- |
| 32% to 41% at FWF, FCT and WWTF; under 10% elsewhere; close to zero for Wellcome | `oa_summarise.py` | `oa_ack_headline.csv` `grant_doi_2025_26` |
| Grant numbers link 89% to 99% at most funders | `oa_link_check.py 20261208` | `oa_link_check_20261208.csv`, `cited_as` = `number_only`, pooled over `period` |
| WWTF DOIs 9% before the fix; 92% after, against 96% for numbers | `oa_link_check.py` (7 Dec and 8 Dec) | `oa_link_check.csv` and `oa_link_check_20261208.csv`, WWTF rows, `pct_real`, pooled |
| 99% of Crossref's grant-to-paper links come from numbers | published | [Crossref, October 2025](https://www.crossref.org/blog/piecing-together-the-research-nexus-uncovering-relationships-with-open-funding-metadata/) |
| 90% reach a page showing the grant; about 1% a dead page | `resolve_check.py`, `resolve_summary.py` | `resolve_summary.csv` `pct_of_answered` (`works_grant`, `broken`) |
| About the same as Crossref DOIs | `persistence_like_for_like.py` | `persistence_like_for_like.csv` `pct_dead_404_410_blocked_counted_working` |
| 241 at CFI | 4 Dec comparison with CFI's list of funded projects (not packaged) | `cfi_dead_pages.csv` |
| About a quarter substantive, a third with format slips, 1.6%, most of that one display glitch | `audit_errors.py` (not packaged; see README) | `audit_totals.csv` |

## Why are funders told to register grant DOIs?

| Number | Source |
| --- | --- |
| About 116 documents; 28, 33, 14, 23 and 28 making the five arguments; the counts for the other eight | Desk research, each quote checked against its source; the documents are linked from the note where quoted |
| 2019 survey of 13 funders; 2022 Knowledge Exchange case study; Barcelona Declaration working group, May 2026 | Published; linked in the note |

## Citing

| Number or chart | Script | File and field |
| --- | --- | --- |
| Chart 1 | `oa_summarise.py` | `oa_ack_headline.csv`: `grant_doi_2025_26` (blue), `correct_id_2025_26` (grey), `first_grant_doi` (year); `figures/1-grant-dois-in-acknowledgements.png` |
| 4 in 10 (FWF, FCT), 3 in 10 (WWTF), under 1 in 10, close to zero | `oa_summarise.py` | `oa_ack_headline.csv` `grant_doi_2025_26` |
| Wellcome since 2019 | `oa_summarise.py` | `oa_ack_headline.csv` `first_grant_doi` |
| 16 funders, 100 papers a year, 12,610 papers | `oa_sample_tei.py` | `oa_ack_by_funder_year.csv`, sum of `n` |
| Numbers fell from about 7 in 10 to 4 or 5 in 10 (FWF, WWTF) | `oa_summarise.py` | `oa_ack_headline.csv` `number_before`, `number_2025_26` |
| FWF 68% to 73%; WWTF 74% to 77% | `oa_summarise.py` | `oa_ack_headline.csv` `correct_id_before`, `correct_id_2025_26` |
| WWTF 70% counting only registered DOIs | `name_checks.py` | `name_checks.csv`, fourth row |
| Wellcome numbers 38% to 63% | `oa_summarise.py` | `oa_ack_headline.csv` `number_before`, `number_2025_26` |
| Never in reference lists | `oa_summarise.py` | `oa_ack_by_funder_year.csv` `pct_doi_in_refs` |
| Give or take about 7 points | arithmetic | `oa_ack_headline.csv` `n_2025_26` (185 to 200): 1.96 × √(0.25 / n) |
| Full text for 64% to 90% of each funder's papers | `fulltext_coverage.py` | `fulltext_coverage.csv` `sampled_years_pct` |
| Reweighting moves the shares by 4 points or less | pre-publication check | `checks/citing_reweighted_by_publisher.csv` `raw_doi` vs `rw_doi` (2025-26) |
| FWF mandatory from late November 2023; FCT two weeks later | Published by the funders | FWF's grant DOI page; FCT's notice to funded institutions |

## Linking

| Number or chart | Script | File and field |
| --- | --- | --- |
| Chart 2 | `oa_award_links.py` (7 Dec) and `oa_award_links.py --tag 20261208 wwtf fwf eu` (8 Dec) | `oa_award_links_by_year.csv` (WWTF before the fix) and `oa_award_links_by_year_20261208.csv` (WWTF after, FWF, EU), `pct_linked_real_grant`; `figures/2-openalex-links-by-year.png` |
| WWTF DOIs 9% and numbers 88% to 97% before the fix; 83% to an empty award | `oa_link_check.py` (7 Dec) | `oa_link_check.csv` WWTF rows: `pct_real` (doi pooled; number_only by `period`), `pct_minted_only` (doi pooled) |
| WWTF DOIs 92% after | `oa_link_check.py 20261208` | `oa_link_check_20261208.csv` WWTF `doi` rows, pooled |
| 11 of 16 funders at 89% to 99% by number; five at 74% to 85% | `oa_link_check.py 20261208` | `oa_link_check_20261208.csv` `number_only` rows, pooled per funder |
| Before the fix: FCT 94%, FWF 86%, WWTF 9%, FRQ 19%, Templeton 27% | `oa_link_check.py` (7 Dec) | `oa_link_check.csv` `doi` rows, pooled per funder |
| After: FCT 95%, FWF 93%, WWTF 92%, FRQ 19%, Templeton 36% | `oa_link_check.py 20261208` | `oa_link_check_20261208.csv` `doi` rows, pooled per funder |
| Fewer than 25 DOI citations for several funders | `oa_link_check.py` | `citations` |
| Almost 9 in 10 WWTF papers linked to some WWTF award | `oa_award_links.py --tag 20261208` | `oa_award_links_by_year_20261208.csv` `pct_linked_any_award`, WWTF 2025 and 2026 (also a README link) |
| WWTF 84% in 2022, under half in 2025-26 before the fix, 72% after | `oa_award_links.py` | `pct_linked_real_grant`, WWTF, in both files |
| EU 70% in 2022 to 51% in 2026; FWF's slide mostly papers with no FWF award | `oa_award_links.py --tag 20261208` | `oa_award_links_by_year_20261208.csv`: `pct_linked_real_grant` (EU); `pct_linked_any_award` vs `pct_linked_real_grant` (FWF) |
| 18% (FCT) and 8% (FWF) of cited DOIs split by a line break | `linebreak_check.py` | `linebreak_dois.csv` `registered_once_joined_across_break` / (`registered_as_written` + `registered_once_joined_across_break`) |
| 3% to 4% (FCT, FWF) and about a quarter (WWTF) unmatched once joined | `linebreak_check.py` | `linebreak_dois.csv` `pct_unmatched_after_join` |
| 81% of split numbers linked, against 93% | `linebreak_check.py` | `linebreak_numbers.csv` `pct_linked` (`written` = split / whole) |
| 1% of Crossref's 250,163 links from a grant DOI; its September 2026 plans | published | Crossref blog posts linked in the note |

## Persistence

| Number | Script | File and field |
| --- | --- | --- |
| 1,966 DOIs from 73 registrants; 1,734 answered; 90%, 9%, 1.2% (20 DOIs at 10 registrants) | `resolve_check.py`, `resolve_summary.py` | `resolve_summary.csv` `sampled_dois`, `pct_of_answered`; `resolve_by_registrant.csv` rows with `broken` > 0 |
| 12% blocked | `resolve_summary.py` | `resolve_summary.csv` `refused` `pct_of_sampled` |
| 1.2% of 1,500 Crossref DOIs vs 1.0% of grant DOIs, counted the same way; 37% blocked | `crossref_resolve_check.py`, `persistence_like_for_like.py` | `persistence_like_for_like.csv` `pct_dead_404_410_blocked_counted_working`, `pct_refused`; also `crossref_resolve_baseline.csv` |
| Crossref's 2024 check: about 3% didn't load | published | linked in the note |
| McDonnell Foundation: 6 of 40 dead, grants from 1987 to 1996 | `resolve_summary.py` | `resolve_by_registrant.csv` McDonnell row; grant years from the DOIs (`10.37717/<year>-<n>`) |
| CFI: 241 DOIs, C$74.8 million | 4 Dec comparison (not packaged) | `cfi_dead_pages.csv` |
| 154 (9%) store an old address, at 12 registrants; 150 forward; 619 (36%) via proposalCENTRAL | `registered_url_check.py` | `registered_url_summary.csv`; `registered_url_moved_by_registrant.csv` |

## Source of truth

`audit_errors.py` tallies the funder-by-funder comparison of 4 December 2026, which isn't packaged (see the README); only its totals are published.

| Number | Script | File and field |
| --- | --- | --- |
| 271,495 DOIs, 71 registrants; 88,129 (32%); 4,268 (1.6%); 63 of 71 | `audit_errors.py` | `audit_totals.csv` |
| 62,148 (23%) substantive, at 61 registrants | `audit_errors.py` | `audit_totals.csv` `dois_with_a_substantive_error_in_the_doi_record` |
| 27,565 out of date, 17,228 of them on top of the errors | `audit_errors.py` | `audit_totals.csv` `dois_out_of_date`, `dois_out_of_date_with_no_other_doi_record_error` |
| Nearly all the funder-side errors one display glitch | `audit_errors.py` | `audit_totals.csv` `largest_count_of_own_data_errors_at_one_registrant` (91%) |
| 11,883 project leads filed as plain investigators at one funder | `audit_errors.py` | `audit_totals.csv` `largest_count_of_project_leads_filed_as_plain_investigators_at_one_registrant` |
| 271,515 records; 58%, 52%, 24% | `completeness.py` | `record_completeness.csv` row `ALL`: `records`, `pct_amount_with_currency`, `pct_investigator`, `pct_institution_ror` |
| FWF, NWO, ANR: no investigators in DOI records; 97% to 100% in their own data | `completeness.py`, `own_data_completeness.py` | `record_completeness.csv` and `own_data_completeness.csv` `pct_investigator` |
| JST, FRQ, American Cancer Society: DOI records are OpenAlex's only source | `funders_and_sources.py`, `registry_ids.py` | provenance of each funder's awards |

## Collisions

| Number | Script | File and field |
| --- | --- | --- |
| FRQ 7.6% shared with the EU (7.7% with any); EU 2.9%; McDonnell 2.6%; most under 1%; zero for prefixed numbers | `collisions.py` | `collisions_by_funder.csv` `pct_shared`, `top_other` |
| 97.8% with the funder's name within 300 characters | `name_checks.py` | `name_checks.csv`, third row |
| 85% of papers name their funder (about 90% of those with an acknowledgement section) | `name_checks.py` | `name_checks.csv`, first and second rows |
| 2.4% of papers with 160 distinctive numbers don't name the funder anywhere | pre-publication check | `checks/name_travel_selection.csv`: Σ `no_name` / Σ `papers` |
| 207467: ERC 16 works, Wellcome 28, none on both | OpenAlex API | README "Check it yourself" |
| DOE proposal 5398 at two facilities | `collisions.py` | `collisions_by_funder.csv` DOE `example_multi` |
| Crossref 2022: 37,608, 716, 12, 704, 700 | published | linked in the note |

## Other arguments, and why the case is still made

| Number | Source |
| --- | --- |
| 856 asserted grant DOIs vs 185,230 grants; NWO 250 and 13; US$1; about 18 months | Published; linked in the note |
| About a quarter of WWTF's cited DOIs match no registered DOI | `linebreak_dois.csv` WWTF `pct_unmatched_after_join` |
| About 40,000 funders in OpenAlex | `funders_and_sources.json` `funders` (39,587) |
| More than 400 sources of funders' own data | `funders_and_sources.json` `funder_own` (422 of `award_sources` 434) |
| Fewer than 100 organizations register grant DOIs | `audit_totals.csv` `registrants`; `resolve_by_registrant.csv` |

## What none of this can tell us, and How I did it

| Number | Script | File and field |
| --- | --- | --- |
| 10% to 36% of each funder's papers have no full text | `fulltext_coverage.py` | 100 − `fulltext_coverage.csv` `sampled_years_pct` |
| 271,569 grant DOIs; 271,515 leaving out test records | `fetch_grant_dois.py`, `completeness.py` | `raw/` line counts; `record_completeness.csv` `ALL` `records` |
| 1,500 Crossref DOIs | `crossref_resolve_check.py` | `crossref_resolve_baseline.csv` `dois` |
| 39,587 funders; 434 sources, all but about a dozen a funder's own data | `funders_and_sources.py` | `funders_and_sources.json` `funders`, `award_sources`, `not_funder_own` |
