# Manifest: which script makes which number

Every chart and number, the script that makes it, and where it lands in `results/`. Run scripts from `scripts/` (`cd scripts; python3 X.py`). Python 3.9+, standard library only. Run order and download times are in `README.md`.

## Charts

| Chart | Script | File and field |
| --- | --- | --- |
| Figure 1 (`figures/1-uptake.png`): share of papers in subscription journals published open, Canadian-led vs led from outside, by publisher and year | `uptake.py`, `chart_data.py` | `chart_data.json` `uptake.<publisher>.ca`, `.for` (counts in `.ca_n`, `.for_n`); also `uptake.json` `<publisher>.<year>.ca_hyb_pct`, `for_hyb_pct` |
| Figure 2 (`figures/2-where.png`): publisher's share of Canadian-led papers vs its share of papers with a US author, by year | `chart_data.py` | `chart_data.json` `where_raw.<publisher>.ca_led_pct`, `.us_pct` (counts `.ca_led_n`, `.us_n`) |
| Figure 3 (`figures/3-corresponding.png`): share of international papers with a corresponding author in Canada, deal publisher vs publishers without a deal, by year | `did_corr.py`, `chart_data.py` | `chart_data.json` `corr.<publisher>.pct`, `corr["No-deal publishers"].pct`; before/after in `did_corr.json` `<publisher>.deal_pre`, `deal_post`, `control_pre`, `control_post` |
| Figure 4 (`figures/4-universities.png`): share published open at universities outside a deal vs the median university in it | `agg.py`, `chart_data.py` | `chart_data.json` `inst[].pct`, `.n`, `.others_median`, `.others_count` |

## Numbers

| Section | Number | Script | File and field |
| --- | --- | --- | --- |
| Data | 1,266,620 papers, 2014 to 2025 | `agg.py`, `chart_data.py` | `chart_data.json` `n_papers_2014_2025` |
| Were the deals used? | year before, start year, year after, per publisher (e.g. Wiley 14% → 68% → 81%; Elsevier 12% → 58% → 64%) | `uptake.py` | `uptake.json` `<publisher>.<year>.ca_hyb_pct` and `for_hyb_pct` |
| | Springer Nature 13% (2022) → 17% (2025) | `chart_data.py` | `chart_data.json` `uptake["Springer Nature"].ca` |
| | 16,875 Canadian-led papers published open at the seven publishers in 2025, by publisher | `uptake.py` | `uptake.json` `_summary.ca_led_hybrid_2025`; `<publisher>.2025.ca_hyb_papers` |
| Publish more with deal publishers? | Wiley 8.4% (2022) → 10.1% (2025) of Canadian-led papers; US 8.3% → 8.8% | `chart_data.py` | `chart_data.json` `where_raw.Wiley` |
| | test: Wiley +10.7%, others +3% to +11%, RSC −4%; same test 3 years early −5% to +22% | `did_where.py` | `did_where.json` `<publisher>.led.did_pct`, `.placebo_led_did_pct`; all Canadian co-authored papers `.any.did_pct` |
| | Wiley records a corresponding author for 95% → 98% of Canadian papers (2022 → 2025); all publishers 87% → 85% | `agg.py` | recomputed from `agg_journal.json` (corr ≠ `unk` over all, by publisher and year); same series for international subscription-journal papers in `corr_robust.json` `coverage_by_year` |
| More Canadian corresponding authors? | raw before → after (Wiley 32.9% → 32.6%, controls 34.1% → 31.1%; Elsevier, SAGE, Cambridge) | `did_corr.py` | `did_corr.json` `<publisher>.deal_pre`, `deal_post`, `control_pre`, `control_post` |
| | within-journal difference: pooled +1.6 [0.4, 2.7]; Wiley +2.8, Oxford +2.2, Elsevier +1.5, SAGE +1.2, Cambridge +7.3 | `did_corr.py` | `did_corr.json` `_pooled.did_pts`, `.ci95`; `<publisher>.did_pts`, `.ci95` |
| | other ways of counting (coverage-weighted +1.4, unweighted +0.9, Springer Nature only +1.6, ...) | `corr_robust.py` | `corr_robust.json` `variants.<name>.did_pts`, `.ci95`, `.per_publisher` |
| | publishers without a deal tested as if they had one: −2.2 to +1.9 | `corr_robust.py` | `corr_robust.json` `fake_deals.range_pts`, `fake_deals.runs` |
| | about 120 papers a year at Wiley; about 280 across the seven deals | `agg.py` | Wiley: 2.8% × 4,157 international papers a year with a corresponding author in Canada or abroad, subscription journals, 2023 to 2025; all seven: 1.6% × 17,740 in 2025 (both summed from `agg_journal.json`, corr `ca` or `for`, intl, subscription journal) |
| | controls: 80%+ corresponding-author records every year | `corr_robust.py` | `corr_robust.json` `coverage_by_year` |
| | about 1 in 6 international papers have corresponding institutions in Canada and abroad | `agg.py` | `agg_journal.json`: corr `mix` / (`ca` + `mix` + `for`), international, subscription journals, 2014 to 2025 (15.9%) |
| Only at universities in the deal? | Memorial 20% (165 papers) vs 82%; Saskatchewan 24% vs 78%; Polytechnique 29% vs 80%; Laval 19% vs 82%; Sherbrooke 17% vs 80%; Regina 9% vs 80% | `chart_data.py` | `chart_data.json` `inst[]` |

`oa.py` is the shared API helper; `defs.py` holds the deal dates, the publishers without a deal, and the left-out imprints. `event_corr.py` (year-by-year version of question 3) and `first_look.py` (publisher × year overview) are checks not used in the post.
