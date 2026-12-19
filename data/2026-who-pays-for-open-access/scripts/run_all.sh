#!/bin/bash
# Re-pull every OpenAlex input and rerun the analysis. Needs OPENALEX_API_KEY in the environment.
# Raw downloads go to scripts/data/ (about 330 MB, not published); outputs are written next to the scripts.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY fetch_ca_sources.py
$PY fetch_ca_works.py 2024 2025
$PY fetch_by_filter.py ca_sources_2024 'type:article|review,publication_year:2024,primary_location.source.country_code:CA'
$PY fetch_by_filter.py ca_sources_2025 'type:article|review,publication_year:2025,primary_location.source.country_code:CA'
$PY fetch_by_filter.py csp_2024 'type:article|review,publication_year:2024,primary_location.source.publisher_lineage:P4310312929'
$PY fetch_by_filter.py csp_2025 'type:article|review,publication_year:2025,primary_location.source.publisher_lineage:P4310312929'
$PY fetch_by_filter.py erudit_2024 'type:article|review,publication_year:2024,doi_starts_with:10.7202'
$PY fetch_cmaj_titles.py 2024
$PY api_counts.py
$PY spike_scan.py
$PY analyze.py > analyze_stdout.txt
$PY apc_destination.py > apc_destination_stdout.txt
$PY csp_options.py > csp_options_stdout.txt
$PY sshrc_asj.py
$PY society_journals_check.py
# NSERC: download the yearly award CSVs into data/nserc/ first (see nserc_publication_grants.py), then:
[ -d data/nserc ] && $PY nserc_publication_grants.py
$PY post_numbers.py > /dev/null
echo DONE
