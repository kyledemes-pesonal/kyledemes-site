# Why register grant DOIs? Data and scripts

The numbers and charts behind the field note that checks the public arguments for grant DOIs against the data. Everything about papers comes from the [OpenAlex API](https://docs.openalex.org) (CC0), including the full text it holds and parses with GROBID. Grant DOI records come from the Crossref and DataCite APIs, downloaded on 4 December 2026. Samples were drawn on 7 and 8 December 2026. `MANIFEST.md` maps every number and chart in the note to its script and file.

## Check it yourself

These links run in a browser with no key. OpenAlex updates daily, so a later click will differ a little.

Counts as of 8 December 2026.

- **Funders in OpenAlex** (about 40,000): https://api.openalex.org/funders?per_page=1 gives `meta.count` 39,587.
- **Grant records and the sources they come from** (more than 400): https://api.openalex.org/awards?group_by=provenance&per_page=200&cursor=* gives 15,338,414 awards. It shows 200 sources a page; follow `meta.next_cursor` twice more to reach all 434.
- **FWF papers citing a grant DOI, 2025-26:** https://api.openalex.org/works?filter=funders.id:F4320321181,publication_year:2025-2026,type:article|review,has_fulltext:true,fulltext.search:10.55776 gives 4,065, against 9,170 FWF papers with full text (https://api.openalex.org/works?filter=funders.id:F4320321181,publication_year:2025-2026,type:article|review,has_fulltext:true), or 44%. This searches the whole full text, not only the acknowledgements, so it runs a few points above the sample's 41%. The same pair of links works for FCT (`F4320334779`, `10.54499`: 8,432 of 20,801, 41%) and WWTF (`F4320321003`, `10.47379`: 168 of 452, 37%).
- **Wellcome, the same check**, leaving out Wellcome Open Research: https://api.openalex.org/works?filter=funders.id:F4320311904,publication_year:2025-2026,type:article|review,has_fulltext:true,primary_location.source.id:!S4210218052,fulltext.search:10.35802 gives 79 of 15,526 (0.5%); the total is the same link without `fulltext.search`.
- **A WWTF paper after OpenAlex's 8 December fix:** https://api.openalex.org/works/W4385497366?select=id,awards lists WWTF grant ICT19-018 (`G5721300252`), and still an award named after WWTF's bare DOI prefix, `10.47379`. The empty award made from the DOI text before the fix, https://api.openalex.org/awards/G2174310920, now serves `G5721300252`.
- **The WWTF grant record carries the DOI:** https://api.openalex.org/awards?filter=doi:10.47379/ict19018 gives one award, ICT19-018, from WWTF's project database.
- **WWTF papers linked to some WWTF award, 2026** (almost 9 in 10): https://api.openalex.org/works?filter=funders.id:F4320321003,publication_year:2026,type:article|review,awards.funder_id:F4320321003 gives 231, against 264 without the last filter (87.5%).
- **Grant 207467 at two funders, no crossover:** the ERC's https://api.openalex.org/awards?filter=funder_award_id:207467 (16 outputs) and Wellcome's https://api.openalex.org/awards?filter=funder_award_id:207467/Z/17/Z (28 outputs). https://api.openalex.org/works?filter=awards.id:G1479667832,awards.id:G2341651039 gives 0 works linked to both.

## Definitions

- **Focus funders**: 19 funders that register grant DOIs and have enough papers to sample (`scripts/common.py`, `FUNDERS`, with each one's DOI prefix and OpenAlex funder ids). CFI, CZI and the Independent Research Fund Denmark are left out of the acknowledgement sample because their grant lists don't use the numbers researchers write, which leaves 16.
- **Real grant**: a grant on the funder's own list, meaning OpenAlex award records that come from the funder's own data or its grant DOI records, not ones made from papers' funding notes (`registry_ids.py`).
- **Acknowledgement text**: the acknowledgement and funding sections of the GROBID full text, sections headed funding, acknowledgements, grant or support, and funding footnotes (`match.py`).
- **Cited grant DOI**: a DOI with the funder's prefix in that text. "Registered" means it is in the funder's Crossref or DataCite records. A line break inside an identifier shows up as a space; `linebreak_check.py` joins such pieces and checks again.
- **Cited grant number**: one of the funder's real grant numbers within 300 characters of the funder's name. DOIs are taken out of the text first, so a DOI never counts as a number.
- **Linked**: the paper's OpenAlex `awards` include the funder's record for that grant (`oa_link_check.py`). An "empty award" is one OpenAlex made from the cited text rather than the funder's record.
- **Persistence outcomes** (`resolve_check.py`, `resolve_summary.py`): each DOI is followed from doi.org. A page "shows the grant" if its text carries the grant's number or title. "Dead" means the site answered 404, 410 or a server error, or sent the DOI to a not-found page. "Refused" means the site blocked an automated check (401, 403, 429 or a bot challenge). Refused DOIs, and those that got no answer at all, are left out of the percentages.
- **Source of truth** (`results/audit_totals.csv`): each grant DOI record compared field by field with the funder's own published grant data, where the funder publishes it. When the two disagreed, the funder's live pages and the original deposit decided which side was wrong. The comparison was done funder by funder by hand-built matchers for each funder's data, so only the totals are published here.
- **Award sources** (`funders_and_sources.py`): the `provenance` of OpenAlex award records. Sources that aren't a funder's own data (grant DOI records and paper funding metadata at Crossref and DataCite, PubMed and Europe PMC funding metadata, third-party aggregators) are listed in the script.

## Run order

```
export OPENALEX_API_KEY=...     # needed for full text (content API) and helpful for everything else
export MAILTO=you@example.org   # optional; identifies you to the Crossref API
cd scripts
python3 fetch_grant_dois.py               # every Crossref grant record and DataCite award -> raw/ (about 160 MB, not shipped)
python3 registrants.py                    # who registers grant DOIs, and since when -> data/registrants.csv
python3 doi_records.py                    # focus funders' DOI records -> data/doi_records.json.gz
python3 registry_ids.py                   # each focus funder's real grants in OpenAlex -> data/registry_ids/
python3 oa_sample_tei.py                  # 100 papers per funder and year with full text -> data/oa_tei_sample.jsonl (about 12,700 full-text fetches)
python3 oa_summarise.py                   # Citing -> results/oa_ack_by_funder_year.csv, oa_ack_headline.csv
python3 oa_counts.py                      # every paper, not a sample: full text with the funder's DOI prefix -> results/oa_grant_doi_in_fulltext_by_year.csv
python3 oa_link_check.py                  # Linking -> results/oa_link_check.csv
python3 oa_award_links.py                 # Linking, by year (chart 2) -> results/oa_award_links_by_year.csv
python3 linebreak_check.py                # identifiers split by a line break -> results/linebreak_dois.csv, linebreak_numbers.csv
python3 resolve_check.py                  # Persistence: 40 DOIs per registrant -> data/resolve_check.jsonl (a few hours; 1 request a second per site)
python3 resolve_summary.py                # -> results/resolve_summary.csv, resolve_by_registrant.csv
python3 registered_url_check.py           # the address each DOI stores vs where it lands -> results/registered_url_*.csv
python3 crossref_resolve_check.py         # the same check on 1,500 random Crossref DOIs -> data/crossref_resolve_check.jsonl
python3 completeness.py                   # which fields DOI records carry -> results/record_completeness.csv
python3 own_data_completeness.py          # the same for funders' own data in OpenAlex -> results/own_data_completeness.csv
python3 collisions.py                     # grant numbers shared between funders -> results/collisions_by_funder.csv
python3 funders_and_sources.py            # funders, awards and award sources in OpenAlex -> results/funders_and_sources.json
python3 fulltext_coverage.py              # share of each funder's papers with full text -> results/fulltext_coverage.csv
python3 persistence_like_for_like.py      # grant DOIs vs Crossref DOIs, counted the same way -> results/persistence_like_for_like.csv
python3 name_checks.py                    # do papers name their funder, and is the number near the name -> results/name_checks.csv

# 8 December 2026, after OpenAlex changed how it matches cited grant DOIs to grant records:
python3 oa_link_check.py 20261208                    # -> results/oa_link_check_20261208.csv
python3 oa_award_links.py --tag 20261208 wwtf fwf eu # -> results/oa_award_links_by_year_20261208.csv
```

The 7 December files (`oa_link_check.csv`, `oa_award_links_by_year.csv`) are kept as the "before the fix" figures; the note's linking numbers and chart 2 use both.

Python 3.9 or later, standard library only. `common.py` holds the funder list and the web helpers. The study ran with an earlier version of these scripts that used the `requests` library for web calls; the shipped versions do the same calls with the standard library. A rerun will drift a little anyway, since OpenAlex, funders' websites and the DOI records all change.

## checks/

Two outputs from the checks run before publishing, against the same sample, kept because the note quotes them. They came from working scripts that aren't packaged here.

- `citing_reweighted_by_publisher.csv`: each funder's 2025-26 and earlier samples reweighted to the publisher mix of all the funder's papers, closed access included (`raw_*` as sampled, `rw_*` reweighted). Behind "moves the shares by 4 points or less".
- `name_travel_selection.csv`: 40 distinctive grant numbers each from Wellcome, the American Heart Association, JST and HFSP, with every full-text paper in OpenAlex that carries them (`fulltext.search`), how many are linked to the funder, and how many don't name the funder anywhere. Behind "2.4% don't name the funder anywhere".

## What's not here, and why

- `raw/`: the full Crossref and DataCite downloads (about 160 MB). `fetch_grant_dois.py` rebuilds them.
- `data/`: the sampled full text and per-paper and per-DOI check files. They hold acknowledgement text, which names people. The scripts rebuild them.
- The funder-by-funder comparison behind the source-of-truth totals, and per-funder error counts. The note is about the pattern, not any one funder. For the same reason the 241 CFI DOIs with dead pages are given as a total (`results/cfi_dead_pages.csv`, from the 4 December comparison with CFI's list of funded projects), not listed.
- The arguments themselves: about 116 public documents, each linked from the note where it's quoted.
