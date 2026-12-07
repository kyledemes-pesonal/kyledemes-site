# Manifest: which script makes which number

Every chart and number in the note, the script that makes it, and where it lands in `results/`. Run scripts from `scripts/` (`cd scripts; python3 X.py`). Python 3.9+, standard library only. Run order is in `README.md`. `post_numbers.py` gathers every number below into `results/post_numbers.json`.

## Charts

| Chart | Script | File and field |
| --- | --- | --- |
| Figure 1 (`figures/1-regions.png`): mining research articles 2016 to 2025 in 25 regions | `s12_regions_all.py`, `chart_data.py` | `chart_data.json` `chart1_regions[].n` (also `regions_all.json` `<country>\|<region>.n`); Lima, Peru has no institutions in OpenAlex under that region name and is left out |
| Figure 2 (`figures/2-focus-areas.png`): BC's focus by area, with an approximate 95% range | `s10_world_union.py`, `s11_bc_union.py`, `a3_opportunity_union.py`, `chart_data.py` | `chart_data.json` `chart2_areas[].focus`, `.focus_low`, `.focus_high`, `.bc` (15 areas shown; deep-sea mining and selenium are in the file but not charted) |

## Numbers

| Section | Number | Script | File and field |
| --- | --- | --- | --- |
| Definition | 212,826 articles 2016 to 2025; parts S 106,896, T 54,571, P 115,486, J 27,243 | `s10_world_union.py` | `world_union.json` `parts_y10` |
| Definition | 169 phrases, 64 title terms, 14 topics, 25 journals | `kwdefs.py`, `defs.py` | `STRONG`, `TITLE_TERMS`, `CORE`, `JOURNALS_V3` |
| Definition | precision: S 85%, T 86%, topic-only 75%, journal-only 71% | hand-read samples | `checks/labels_v3.tsv` (set S), `checks/labels_T_2026-12-03.tsv`, `checks/labels_union.tsv` (Ponly, Jonly) |
| Where BC stands | BC 1,111 articles; 0.52% of the world | `s11_bc_union.py`, `a3_opportunity_union.py` | `opportunity_union.json` `bc`, `base` |
| Where BC stands | 15th of 25 regions; Ontario 3,098; BC 35.9% of Ontario; Beijing 23,495 | `s12_regions_all.py` | `regions_all.json`; `post_numbers.json` `bc_region_rank`, `bc_vs_ontario_pct` |
| Where BC stands | Canada sixth, 7,332 articles | `s10_world_union.py` | `world_union.json` `countries_y10` |
| Caveats | BC's share by part: topics 0.48%, keywords 0.64%, journals 1.27% | `a3_opportunity_union.py` | `opportunity_union.json` `parts.P`, `.keywords`, `.J` `.share` |
| Where BC stands out | focus by area (carbon in mine waste 21x, ore sorting 5.0x, tailings 4.3x, Indigenous 4.1x, social licence 2.9x, critical minerals 1.3x, coal 0.54x, AI 1.5x) | `a3_opportunity_union.py` | `opportunity_union.json` `rows[].focus` |
| Where BC stands out | highly cited 2016 to 2023: BC 22% (196 of 901), world 10%, world with an institution 13% | `a1b_bc_collab_union.py`, `s14_world_affiliated.py` | `bc_collab_union.json` `top10_share`, `world_top10_affiliated`; `opportunity_union.json` `world_top10` |
| Where BC stands out | critical minerals BC 60 then 59, world +68% | `a3_opportunity_union.py` | `rows[theme=critical_minerals]` `bc_p1`, `bc_p2`, `growth` |
| Who BC works with | UBC 72%; over a third via the Keevil institute or MDRU (294 of 794) | `a1b_bc_collab_union.py`, `post_numbers.py` | `bc_collab_union.json` `share_ubc`; `post_numbers.json` `ubc_keevil_or_mdru` |
| Who BC works with | UVic 63, SFU 64, UNBC 40 | `a1b_bc_collab_union.py` | `bc_collab_union.json` `bc_orgs` |
| Who BC works with | companies 20%; world with an institution 5.8% | `a1b_bc_collab_union.py` | `share_company`, `world_company_share_affiliated` |
| Who BC works with | Teck 30, SRK 28, BGC 20, Goldcorp 19, Klohn Crippen Berger 12 | `a1b_bc_collab_union.py` | `companies_bc` |
| Who BC works with | other Canadian 27%: Alberta 67, Waterloo 32, Queen's 31, GSC 29 | `a1b_bc_collab_union.py` | `share_other_canada`, `external` |
| Who BC works with | abroad 55%; China 71 then 110, US 74 then 65, Australia 43 then 50 | `a1b_bc_collab_union.py` | `share_intl`, `countries_by_period` |
| Investment | tailings 10 then 30, world +88%, 10 of 25 highly cited, 17 of 40 with a BC company | `a3_opportunity_union.py` | `rows[theme=tailings_safety]` `bc_p1`, `bc_p2`, `growth`, `bc_top10_hits`, `bc_top10_n`, `bc_company` |
| Investment | carbon in mine waste 19 of 170, 14 then 5, world +74% | `a3_opportunity_union.py` | `rows[theme=carbon_mineralization]` |
| Investment | communities 33% (Indigenous) to 43% (social licence) highly cited; Indigenous 9 then 25 | `a3_opportunity_union.py` | `rows[theme=indigenous]`, `rows[theme=social_licence_community]` `bc_top10`, `bc_p1`, `bc_p2` |
| Investment | AI and digital mining: world +253% | `a3_opportunity_union.py` | `rows[theme=ai_digital]` `growth` |
| What none can tell us | one in four with no institution (25.5%) | `s10_world_union.py` | `world_union.json` 1 − `affiliated_y10` / `parts_y10.U` |
| What none can tell us | six of 15 areas under 50 BC articles | `post_numbers.py` | `post_numbers.json` `areas_under_50` |
