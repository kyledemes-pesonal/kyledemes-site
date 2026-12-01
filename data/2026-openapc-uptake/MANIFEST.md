# Manifest: which script makes which number

Run scripts from `scripts/` in the order in `README.md`. `post_numbers.py` prints every OpenAlex-dependent number in the post from `results/` (written to `post_numbers.json`). Files are in `results/`. "pvl" = `paid_vs_list_summary.json`, "cov" = `coverage_summary.json`, "oa" = `openapc_summary.json`.

## Post section to file

| Post section | Number or chart | Script | File and field |
| --- | --- | --- | --- |
| Short version, What OpenAPC is | 273,181 articles, €569M, 489 reporters; 268,575 agreement rows, 4,219 opt-outs, 264,356 agreement articles, 25,219 with a cost; OpenAPC headline 298,400 and €629M | `01_openapc_counts.py` | oa: `fee_articles`, `fee_total_eur`, `fee_institutions`, `agreement_rows_all`, `agreement_rows_opt_out`, `agreement_articles`, `agreement_articles_with_cost`, `openapc_readme_headline_*` |
| Who reports | 104 (2014) and 305 (2024) institutions sending fees; 512 in OpenAPC for 2024; the dip around 2020 | `01_openapc_counts.py` | `reporting_by_year.csv` `institutions_sending_fees`, `institutions_in_openapc` |
| | 95% European; Germany 131,676 articles, 40% (2020 to 2024) | `01_openapc_counts.py` | oa: `europe_2020_2024_articles`, `germany_2020_2024_articles`, `all_2020_2024_articles` |
| | 2024: 21,844 fee-paid; 61,074 agreement articles, 8,735 with a cost | `01_openapc_counts.py` | `reporting_by_year.csv` row 2024 |
| | Hybrid 56% (2014) to 13% (2024); 98 institutions 22% to 11% | `01_openapc_counts.py` | `hybrid_share_by_year.csv`; oa: `hybrid_panel_institutions` |
| | Gates 12,407 (2015 to 2024); UK 53,452 to 2019 | `01_openapc_counts.py` | oa: `gates_*`, `uk_*` |
| | Chart 1, `figures/1-reporting-by-year.png` (articles by year, with and without a per-article cost) | `01_openapc_counts.py` | `reporting_by_year.csv` 2010 to 2024 |
| | Country table (2020 to 2024) | `01_openapc_counts.py` | `country_table_2020_2024.csv` |
| Coverage | 99.7% of rows found; about 10% left out of both sides | `09_coverage.py` | cov: `rows` |
| | 1 in 24 and about 1 in 55 (2023: 64,883 and 28,909 of 1,575,962) | `09_coverage.py` | `coverage_by_year.csv` row 2023 |
| | Priced share without UK reports: peak 2.4% (2020), 1.8% (2023) | `09_coverage.py` | `coverage_by_year.csv` `share_with_price_without_uk_reporters` |
| | Chart 2 (`figures/2-coverage-by-country.png`) and country shares (Finland 48%, Germany 30%, Switzerland and Austria 29%, Ireland 24%, France 13%, US 0.4%, Canada 3.3%); 12 of 20 with none | `03_openalex_bases.py`, `07_authorships_2023.py`, `09_coverage.py` | `coverage_by_country_2023.csv` `share_reported_by_own_institutions`, `of_which_with_price` |
| | UK 4%, others under 3% via co-authors elsewhere | `09_coverage.py` | `coverage_by_country_2023.csv` `share_in_openapc_from_any_reporter` |
| | Gates 2023: 1,489 articles, 931 with a US author | `09_coverage.py` | cov: `gates_2023_*` |
| | 215 reporters outside Canada, median 41%; Germany 51%, Finland 68%, Switzerland 47%, France 9%; 40 Canadian at 5% | `06_reporter_ids.py`, `09_coverage.py` | cov: `median_share_*`; `coverage_reporters_2023.csv` |
| | 84% of 2023 gold and hybrid articles have a corresponding institution | `03_openalex_bases.py` | `bases_by_year.csv` 2023 `with_corresponding_institution` / (`gold` + `hybrid`) |
| Canada | 8,308 agreement rows (Sage deals), 89 institutions, 2021 to 2025, none with a cost; Calgary 929 (2008 to 2016); York 240 rows, 220 DOIs, none in the fee file | `10_canada.py` | `canada.json` |
| | CRKN, CARL, agency and consortium statements | (sources linked in the post) | not made by a script |
| List price vs paid | 271,736 matched (615 under a merged DOI); OpenAlex uses the OpenAPC fee for 271,110 same-DOI matches and 3 of the 615 merged | `05_join.py`, `08_paid_vs_list.py` | pvl: `matched*`, `*_apc_paid_equals_openapc` |
| | 2021 to 2025: median 97%, €254M vs €271M, 44% close, 36% below, 20% above | `08_paid_vs_list.py` | pvl: `paid_2021_2025` |
| | Gates Foundation 67% close | `08_paid_vs_list.py` | pvl: `paid_2021_2025_gates_foundation.share_within_10pct` |
| | Chart 4 (`figures/4-paid-vs-list-by-publisher.png`) and publisher figures (Springer Nature 58%, PLOS 56%, MDPI 48% below; † = no year-by-year price) | `08_paid_vs_list.py` | `paid_vs_list_by_publisher.csv` |
| | Chart 3 (`figures/3-paid-vs-list-by-year.png`); published 2012 to 2018 median 66%; no pre-2019 year prices; 81% with a year price from 2019 | `08_paid_vs_list.py` | `paid_vs_list_by_pub_year.csv`; pvl: `published_2012_2018*`, `published_2019_2025_share_with_list_price_for_pub_year` |
| | 25% of hybrid without a list price; 3,165 labelled diamond, €829 median, 2,724 with no fee on record | `08_paid_vs_list.py` | pvl: `hybrid_share_without_list_price`, `labelled_diamond*` |
| | VAT: half of German fees above list sit within 4% of list plus 19% | `08_paid_vs_list.py` | pvl: `vat_check_2021_2025` |
| What none of this can tell us | 91 priced agreements, 143 institutions (142 in Germany), €217M | `01_openapc_counts.py` | oa: `contracts_with_cost_*` |
