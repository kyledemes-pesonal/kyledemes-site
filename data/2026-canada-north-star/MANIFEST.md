# Manifest: which script makes which number

Every number and chart in the post, the script that makes it, and where it lands in `results/`. Run scripts from `scripts/` (`cd scripts; python3 X.py`); `OPENALEX_API_KEY` is optional. Python 3.9+, standard library only. `post_numbers.py` recomputes every OpenAlex number below from the saved files and writes them to `post_numbers.json` (keys in the last column, after "pn:"). Percentages in the post are rounded from these one-decimal values.

## Run order

| Step | Command | Writes (in `results/`) |
| --- | --- | --- |
| 1 | `python3 pull_partners.py` | `partners.json` |
| 2 | `python3 pull_region_papers.py` | `region_papers.json` |
| 3 | `python3 fractional_regions.py` | `fractional_regions.json` |
| 4 | `python3 intl_share_peers.py` | `intl_share_peers.json` |
| 5 | `python3 pull_funders.py` | `funders.json` |
| 6 | `python3 he_peers.py` | `he_peers.json` |
| 7 | `python3 megapartners.py` | `megapartners.json` |
| 8 | `python3 world_share_and_overlap.py` | `world_share_and_overlap.json` |
| 9 | `python3 area_names.py` | `area_names.json` |
| 10 | `python3 chart_rows.py` | `chart_rows.json` |
| 11 | `python3 post_numbers.py` | `post_numbers.json` |

## Post section to file

`partners.<year>.<group>` is the number of Canadian articles with a co-author in that partner group (`US`, `EU27`, `CN`, `IN`, `GULF`, `ASEAN`, `AFRICA`, ...), and `partners.<year>.total` is all Canadian articles. `region_papers.regions.<region>.<year>.pct_intl` is the share of Canada's internationally co-authored articles with a co-author in that trade region. For the capability areas, `megapartners.<area>.years.<year>` holds `intl` (international articles), `us`, `cn`, `others_any` (a co-author from a country other than Canada, the US and China), `others_only` (no US or Chinese co-author) and `others_only_cnhk` (the same, with Hong Kong and Macao counted as China); the post pools 2021 to 2025.

| Post section | Number or chart | Script | File and field |
| --- | --- | --- | --- |
| Short version, Diversifying, Reach | 72.5% of goods exports to the US; 12% to Europe | typed from the Global Affairs Canada 2025 trade update | `scripts/regions.py` `EXPORTS_2025`, copied to `region_papers.json` `exports_2025` |
| | US co-author on 42% of internationally co-authored articles in 2025; European on 45% | `pull_region_papers.py` | `region_papers.json` `regions.US.2025.pct_intl`, `regions.Europe & Central Asia.2025.pct_intl`; pn: `diversifying.us_share_of_intl.2025`, `diversifying.europe_share_of_intl.2025` |
| Diversifying | 57% of 2025 articles with a co-author abroad, 41% in 2010 | `pull_partners.py` | `partners.json` `<year>.intl / total`; pn: `diversifying.intl_share_2010/2025` |
| | US 46% (2010), 41% (2020), 42% (2025); Europe ahead every year since 2016; Indo-Pacific 26% to 38% | `pull_region_papers.py` | `region_papers.json` `regions.<region>.<year>.pct_intl`; pn: `diversifying.us_share_of_intl`, `europe_ahead_of_us_every_year_from`, `indopac_share_of_intl` |
| | EU 13.0% to 19.8% of all Canadian articles; China 3.5% to 10.4% | `pull_partners.py` | `partners.json` `<year>.EU27`, `<year>.CN`; pn: `diversifying.eu27_share_of_all`, `china_share_of_all` |
| | African, Gulf and ASEAN shares grew three to five times (4.2, 5.0 and 3.2 times) | `pull_partners.py` | pn: `diversifying.growth_2010_to_2025_x` |
| | India 2.3% in 2025, 2.2% in 2023, 0.8% in 2010; Gulf flat since 2023 | `pull_partners.py` | pn: `diversifying.india_share_of_all`, `gulf_share_of_all` (also `reach.india_share_of_all`) |
| | Split evenly across partner countries: US 26%, Europe 33% in 2025 | `fractional_regions.py` | `fractional_regions.json` `2025`; pn: `diversifying.fractional_2025` |
| | 71.7% on a balance-of-payments basis | Statistics Canada trade release (not a script) | linked from the post's caveats |
| | Chart 1: exports and research by region, 2025 | `chart_rows.py` | `chart_rows.json` `chart1` |
| | Chart 2: research share by region, 2010 to 2025 | `chart_rows.py` | `chart_rows.json` `chart2` |
| Autonomy | Canada 57%, Germany and France about the same (58% and 55%), US 39% | `intl_share_peers.py` | `intl_share_peers.json` `<cc>.share`; pn: `autonomy` |
| | 134 countries; self-reliance and collaboration at the same time for high-income countries | the *Research Policy* study linked in the post | not re-run here |
| Short version, Capabilities | 12 of 14 areas with other countries on more papers than the US or China; space and batteries the exceptions | `megapartners.py` | pn: `capabilities.others_ahead_of_both`, `one_partner_ahead` |
| Capabilities | All research: other countries 70%, US 42%, China 18%; 44% with no US or Chinese co-author | `megapartners.py` | `megapartners.json` `all`; pn: `capabilities.all.others/us/china/neither` |
| | Pharmaceuticals 74%, biotech 72%, food, fintech and semiconductors 70%, quantum 69% (defence studies, 76% of 50 papers, is left out as too small) | `megapartners.py` | pn: `capabilities.areas.<area>.others`, `top5_others` |
| | More than half with no US or Chinese co-author: semiconductors, biotech, food, critical minerals | `megapartners.py` | pn: `capabilities.neither_over_50`, `areas.<area>.neither` |
| | US bigger in quantum (45%) and pharmaceuticals (40%); China in space (66%), batteries (58%), telecom (49%), energy (45%) | `megapartners.py` | pn: `capabilities.areas.<area>.us/china` |
| | China on 58.5% of the world's battery articles and 35.9% of its energy articles, 2021-2025 | `world_share_and_overlap.py` | `world_share_and_overlap.json` `world_<area>.pct_cn`; pn: `capabilities.world_china_share` |
| | Space 66% China against 43% others; batteries 58% against 46%; energy 45% against 59%; telecom 49% against 63% | `megapartners.py` | pn: `capabilities.areas.<area>.china/others` |
| | 425 Canadian articles (2021-2025) in both batteries and transportation (261 of them with a co-author abroad) | `world_share_and_overlap.py` | `world_share_and_overlap.json` `ca_batteries_and_transport`; pn: `capabilities.batteries_and_transport_overlap` |
| | Counting Hong Kong and Macao with China lowers the no-US-or-China share by at most 2.2 points (quantum) | `megapartners.py` | pn: `capabilities.max_neither_drop_cnhk`, `areas.<area>.neither_drop_cnhk` |
| | Defence studies: 50 papers | `megapartners.py` | pn: `capabilities.defence_papers` |
| | Chart 3: US, China and other countries by capability area | `chart_rows.py` | `chart_rows.json` `chart3` |
| Reach | Horizon Europe credited on 33 Canadian articles in 2021 and 1,041 in 2025; the US shows the same rise (0.2 to 7.3 per 1,000 articles; Canada 0.3 to 9.5) | `pull_funders.py`, `he_peers.py` | `funders.json` `horizon_europe_on_ca.<year>.horizon_europe`; `he_peers.json`; pn: `reach.horizon_europe_on_ca`, `horizon_europe_per_1000` |
| | Africa 4.6% of Canadian articles in 2025, 1.1% in 2010 | `pull_partners.py` | pn: `reach.africa_share_of_all` |
| | Global Affairs Canada: 1,496 articles 2016-2025; 116 to 197 a year since 2017; 141 in 2025; 85% open access; 39% with an African co-author; 56% with no Canadian institution; top topics maternal and child health, child nutrition, tuberculosis | `pull_funders.py` | `funders.json` `GAC`; pn: `reach.gac` |
| | IDRC: about 600 a year (614 on average, 606 in 2025); 44% with an African co-author | `pull_funders.py` | `funders.json` `IDRC`; pn: `reach.idrc` |
| | Grand Challenges Canada: 1,418 articles 2016-2025 | `pull_funders.py` | `funders.json` `GCC.n_2016_2025`; pn: `reach.gcc_articles_2016_2025` |
| | "About 150 and 600 mostly open articles a year" (short version) | `pull_funders.py` | `funders.json` `GAC` and `IDRC`: `n_2016_2025 / 10`, `oa / n_2016_2025` (85% and 81%) |
| | Nordic co-authors on 5.0% of Canadian articles in 2025 and 16.4% of Arctic and northern ones | earlier note's data folder | [`data/2026-canada-nordic-collab`](../2026-canada-nordic-collab/) |
| So how does research support North Star? | Repeats numbers from the sections above | as above | as above |
| How I did it | Check-it-yourself link | live API | see `README.md`, "Check the headline numbers in a browser" |
