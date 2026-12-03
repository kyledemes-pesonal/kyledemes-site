"""Shared definitions (v2, 1 Dec 2026, after the verification pass)."""
# Deal start years (CRKN licences; IOP from 15 Dec 2021, counted from 2022)
DEALS = {'SAGE': 2021, 'Cambridge UP': 2022, 'IOP': 2022, 'Wiley': 2023, 'Elsevier': 2024, 'Oxford UP': 2024,
         'RSC': 2025}
# Publishers with no CRKN read-and-publish deal. v1 (21 Nov) pooled all nine in CONTROLS_ALL. v2 (1 Dec 2026) keeps
# only those whose corresponding author is recorded on at least 80% of international papers in their subscription
# journals in every year 2014-2025 (coverage_by_year in results/corr_robust.json): Springer Nature, Taylor & Francis, ACS.
# The others break over time (AIP 0-90%, Emerald 4% in 2014-15, APS 34-64%, Wolters Kluwer 60-71% with a change in how
# dual affiliations are parsed). Taylor & Francis and ACS give CRKN members small APC discounts (25%, USD 250), so
# Springer Nature alone is reported as a check.
CONTROLS_ALL = ['Springer Nature', 'Taylor & Francis', 'ACS', 'Wolters Kluwer', 'APS', 'AIP', 'Emerald',
                'De Gruyter Brill', 'Thieme']
CONTROLS = ['Springer Nature', 'Taylor & Francis', 'ACS']
LAST = 2025  # 2026 is a partial year
YEARS = list(range(2014, LAST + 1))
# Imprints inside a deal publisher's lineage that its CRKN deal doesn't cover: counted as 'Other'.
# Mary Ann Liebert (bought by SAGE in 2023), Hindawi (fully OA, under Wiley), Cell Press and KeAi (under Elsevier;
# the CRKN Elsevier licence excludes Cell Press and The Lancet).
EXCLUDE_IMPRINTS = {'P4310320443': 'Mary Ann Liebert', 'P4310319869': 'Hindawi', 'P4310315673': 'Cell Press',
                    'P4310320345': 'KeAi'}
EXCLUDE_SOURCE_PREFIX = ('The Lancet', 'Lancet ')
IMPRINT_PARENT = {'P4310320443': 'P4310320017', 'P4310319869': 'P4310320595', 'P4310315673': 'P4310320990',
                  'P4310320345': 'P4310320990', 'lancet': 'P4310320990'}


def publisher_count(pc, ic, pop, y, pid):
    """publisher_counts.json count for publisher id pid, minus the imprints/journals its deal doesn't cover"""
    n = pc[pop][str(y)].get(pid, 0)
    if pop in ic:
        n -= sum(v for k, v in ic[pop][str(y)].items() if IMPRINT_PARENT.get(k) == pid)
    return n
