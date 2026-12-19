# Manifest: which script makes which number

Every number and chart in the post, the script that makes it, and where it lands in `results/`. Run scripts from `scripts/` (`cd scripts; python3 X.py`); the fetch scripts need `OPENALEX_API_KEY`. Python 3.9+, standard library only. `post_numbers.py` recomputes every OpenAlex number below from the saved files and writes them to `post_numbers.json` (keys in the last column, after "pn:"). The post rounds these; unrounded values are in `results.json` and `apc_destination.json`. Money is CAD.

## Run order

| Step | Command | Writes |
| --- | --- | --- |
| 1 | `python3 fetch_ca_sources.py` | `data/ca_sources.json` (not published) |
| 2 | `python3 fetch_ca_works.py 2024 2025` | `data/ca_works_<year>.jsonl` (not published) |
| 3 | `python3 fetch_by_filter.py <name> '<filter>'` (five filters in `run_all.sh`) | `data/<name>.jsonl` (not published) |
| 4 | `python3 fetch_cmaj_titles.py 2024` | `cmaj_titles_2024.json` |
| 5 | `python3 api_counts.py` | `api_counts.json`, `urls.txt` |
| 6 | `python3 spike_scan.py` | `spike_scan.json` |
| 7 | `python3 analyze.py` | `results.json`, `tables.md` |
| 8 | `python3 apc_destination.py` | `apc_destination.json`, `apc_destination.md`, `publisher_countries.json` |
| 9 | `python3 csp_options.py` | `csp_options.json` |
| 10 | `python3 sshrc_asj.py` | `sshrc_asj.json` |
| 11 | `python3 society_journals_check.py` | `society_journals_check.json` |
| 12 | `python3 nserc_publication_grants.py` (needs NSERC's CSVs in `data/nserc/`) | `nserc_publication_grants.json` |
| 13 | `python3 post_numbers.py` | `post_numbers.json` |

## Post section to file

In `results.json`, `2024.Q3_apc_cc.<field>` holds the APC figures for articles with a Canadian corresponding author (`apc_list_cad_total`, `apc_list_cad_hybrid`, `apc_list_usd_in_ca_sources`, `hybrid_missing_apc_list`), `2024.Q4_canadian_venues.share_of_field_pct_journals_excl_backfile.<field>` the share of Canadian-authored articles in Canadian-based journals, and `2024.Q4_canadian_venues.groups.<field>` the publisher groups behind charts 1 to 3. Fields are `SSH`, `STEM` and `Health`.

| Post section | Number or chart | Script | File and field |
| --- | --- | --- | --- |
| Short version, each field section | 17% (social sciences and humanities), 3% (science and engineering), 8% (health) of Canadian-authored articles in Canadian-based journals | `analyze.py` | `results.json` `2024.Q4_canadian_venues.share_of_field_pct_journals_excl_backfile`; pn: `all.canadian_based_share_pct` |
| Short version, SSHRC section, charts 4 and 5 | $7.6M a year from SSHRC to 177 journals | `sshrc_asj.py` | `sshrc_asj.json` `journals`, `per_year_cad`; pn: `ssh.sshrc_journals`, `sshrc_per_year_cad_m` |
| | $3.2M a year to Coalition Publica ($10M over six years from CFI, $1.5M a year from SSHRC); $10.8M in all | the CFI and SSHRC announcements linked in the post | not a script |
| Short version, Three side by side | about $154M in APCs at list price, 2024 | `analyze.py` | `results.json` `2024.Q3_apc_cc.Total.apc_list_cad_total`; pn: `all.apc.apc_cad_m` |
| | about 4% of it to Canadian-based journals ($5.6M) | `analyze.py` | `2024.Q3_apc_cc.Total.apc_list_usd_in_ca_sources` × 1.38; pn: `all.apc.in_canadian_based_journals_pct` |
| | about 1.5% ($2.3M) to Canadian publishers | `apc_destination.py` | `apc_destination.json` `by_field.<field>.countries` (`cc` CA), summed; pn: `all.destination.canada_pct`, `canada_cad_m` |
| Two ways to pay, How I did it | 116,750 articles and reviews | `fetch_ca_works.py`, `api_counts.py` | `results.json` `2024.corresponding.works`; `api_counts.json` `checks.Q1_2024_total`; pn: `all.works_2024` |
| Social sciences and humanities | Chart 1: who publishes, 4,449 articles; 84% with Canadian publishers | `analyze.py` | `2024.Q4_canadian_venues.groups.SSH`; pn: `ssh.chart1` |
| | 72% in university- and society-run journals, including Érudit's | `analyze.py` | groups `Universities, societies and other Canadian hosts` + `Érudit (DOI 10.7202)`; pn: `ssh.universities_societies_erudit_pct` |
| | most university- and society-run articles on OJS (83%) | `analyze.py` | `groups.SSH.rest_on_ojs_n`; pn: `ssh.universities_societies_on_ojs_pct` |
| | 230 journals at least a quarter Canadian-authored; none an APC-charging open access journal; 36 with hybrid articles; 13 of those with international publishers | `analyze.py` | `2024.Q5_ca_journals_as_businesses.journals` (`field`, `ca_pct`, `category`, `oa_status`, `host_group`); pn: `ssh.journals_25pct_canadian`, `of_them_oa_journals_with_apc`, `of_them_with_hybrid_articles`, `hybrid_with_international_publishers` |
| | about $27M in APCs, two-thirds hybrid, all but $1.1M outside Canadian-based journals | `analyze.py` | `2024.Q3_apc_cc.SSH`; pn: `ssh.apc` |
| | 1.4% to Canadian publishers, mostly JMIR; 41% to US-based ones, mostly SAGE and Wiley | `apc_destination.py` | `by_field.SSH.countries`, `by_field.SSH.top_publishers`; pn: `ssh.destination` |
| | SSHRC up from about $3.3M a year; $2,000 an article, $52,000 cap; diamond from 2028 | SSHRC's July 2025 webinar slides, linked in the post | not a script |
| | Érudit income $7.23M ($3.16M, $3.09M, $0.95M); 188 journals through CRKN | Érudit's 2025-26 annual report and CRKN's page, linked in the post | not a script |
| Science and engineering | Chart 2: who publishes, 1,658 articles; 69% with Canadian publishers; CSP 42% | `analyze.py` | `2024.Q4_canadian_venues.groups.STEM`; pn: `stem.chart2` |
| | NSERC Scientific Publication Grants: 17 to 25 a year, $0.14M to $0.25M, 1991 to 1994; none after | `nserc_publication_grants.py` | `nserc_publication_grants.json` `FY1991` to `FY1996` |
| | about $77M in APCs, $1.8M to Canadian-based journals | `analyze.py` | `2024.Q3_apc_cc.STEM`; pn: `stem.apc` |
| | 1.3% to Canadian publishers, most of it to CSP; 32% to the Netherlands, almost all Elsevier | `apc_destination.py` | `by_field.STEM`; pn: `stem.destination` |
| Health | Chart 3: who publishes, 2,794 articles; 61% with Canadian publishers; international publishers 32% | `analyze.py` | `2024.Q4_canadian_venues.groups.Health`; pn: `health.chart3` |
| | about nine health-adjacent SSHRC journals, about $0.40M a year | `sshrc_asj.py` | `sshrc_asj.json` `health_adjacent`; pn: `ssh.sshrc_health_adjacent`, `sshrc_health_adjacent_per_year_cad_m` |
| | about $51M in APCs, $2.8M to Canadian-based journals | `analyze.py` | `2024.Q3_apc_cc.Health`; pn: `health.apc` |
| | 1.7% to Canadian publishers, mostly JMIR | `apc_destination.py` | `by_field.Health`; pn: `health.destination` |
| The three side by side | Chart 4: 23%, 46% and 31% of Canadian-authored articles by field; 17%, 3% and 8% in Canadian-based journals | `analyze.py` | `2024.Q1_counts.share_pct`; pn: `all.field_share_of_canadian_authored_pct`, `all.canadian_based_share_pct` |
| | Chart 5: APCs by field ($26.5M, $77.3M, $50.6M; $154.4M for the three, plus $0.02M with no field) against $10.8M in grants | `analyze.py`, `sshrc_asj.py` | pn: `<field>.apc.apc_cad_m`; grants as above |
| | just over half of APC money in hybrid journals (54%) | `analyze.py` | pn: `all.apc.hybrid_share_pct` |
| | Chart 6 and the text: two-thirds to Europe (67.5%), 30% to the US; health 30% US, 28% Netherlands, 15% Germany, 13% Switzerland, 11% UK | `apc_destination.py` | `apc_destination.json` `by_field.<field>.countries`; pn: `all.destination.europe_pct`, `pct_by_country`; `health.destination.pct_by_country` |
| | of the $5.6M to Canadian-based journals, $3.6M to ones published by international companies | `apc_destination.py` | `ca_journal_x_ca_publisher_cad` (`ca_journal=True`, `ca_publisher=False`); pn: `all.canadian_based_journals_international_publisher_cad_m` |
| | CRKN deals saved more than $50M in APCs in 2025 | CRKN's page, linked in the post | not a script |
| Caveats | about 16% of hybrid articles have no list price | `analyze.py` | `2024.Q3_apc_cc.Total.hybrid_missing_apc_list / hybrid_n`; pn: `all.apc.hybrid_no_list_price_pct` |
| | with Canadian society journals OpenAlex lists elsewhere, closer to 5% (4.8%) | `society_journals_check.py` | `society_journals_check.json` `by_field.All.with_them_pct`; pn: `all.with_society_journals_listed_elsewhere_pct` |
| Questions: scale and fit | CSP's roughly 2,100 articles cost about $7.5M at $3,600 | `csp_options.py` | `csp_options.json` `n`, `all_cost`; pn: `csp_options.csp_articles_2025`, `all_22_cost_cad_m` |
| | 97% of science and engineering and 92% of health articles outside Canadian-based journals | `analyze.py` | pn: `all.outside_canadian_based_pct` |
| | less than 2% to Canadian publishers in any field | `apc_destination.py` | pn: `all.max_field_canadian_publisher_pct` |
| | 188 of the 19,753 open access articles paid through CRKN's deals were with CSP | CRKN's 2026 year in review, linked in the post | not a script |
| NSERC support for CSP | Chart 7: three open access journals diamond $0.78M; tri-agency APCs $0.85M (281 articles); SSHRC-sized grants $1.1M (15% of cost); 13 mostly Canadian journals $4.7M (two just over half Canadian-authored); all 22 $7.5M; with federal scientists' articles $1.27M | `csp_options.py` | `csp_options.json` `oa3_cost`, `paid_tri_cad`, `n_paid_tri`, `sshrc_style_grant`, `mostly_ca_cost`, `by_journal.<journal>.ca_pct`, `all_cost`, `covered_paid_list_apc_cad`; pn: `csp_options` |
| How I did it | 39,130 of the 70,960 articles with a Canadian corresponding author | `analyze.py` | `2024.Q3_apc_cc.Total` (`gold_n` + `hybrid_n`), `2024.corresponding.canadian_corresponding`; pn: `all.apc_population_gold_hybrid`, `all.canadian_corresponding` |
| | price adjustments: CAD prices (210 articles), CSP hybrid (309, $0.93M), CMAJ (251 items set to zero) | `analyze.py` | `2024.apc_adjustments_cc`; pn: `all.price_adjustments_cc` |

## Checks

- `results.json` `_validation`: each count from the paged records against the API's own count (`api_counts.json`); all match on the 18 December pull.
- `spike_scan.json`: Canadian-based sources with at least 40 articles in 2024 and more than three times as many as in 2025, listed for a manual look. On a 10 December pull this caught the back file of *Cahiers francophones de soins palliatifs* (255 works dated 2024), which is left out (`BACKFILE` in `analyze.py`); 14 of its works were still dated 2024 on 18 December. The other sources it lists are kept.
- `tables.md` and `apc_destination.md`: the same results as readable tables.
