"""Print one university's summary card by card (a reading aid, not part of the pipeline).

  python3 checks/show_university.py uvic ubc
"""
import json, os, sys

for slug in sys.argv[1:]:
    o = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', slug, 'summary.json')))
    print('=' * 20, o['name'], {k: o[k] for k in ('papers', 'works', 'large', 'days_so_far', 'pulled')}, 'min/paper', round(o['minutes_per_paper'], 1))
    s = o['signature']; print('SIGNATURE usual %.4f%% min %d topics %d' % (100 * s['usual_share'], s['min_papers'], s['topics_this_year']))
    for r in s['rows']: print('   %-58s %3d of %6d = %.2f%%  (%.0fx)  small-team %d  %s' % (r['topic'][:58], r['papers'], r['world'], 100 * r['share'], r['times_usual'], r['small_team_papers'], r['topic_id']))
    for r in s.get('set_aside', []): print('   set aside (big teams): %-40s %d papers, %d small-team' % (r['topic'][:40], r['papers'], r['small_team_papers']))
    r = o['rising']; print('RISING candidates', r['candidates'])
    for c in ([r['top']] if r['top'] else []) + r['runners_up']:
        print('   %-58s %s ups %d ratio %.2f breakout %s  share %.2f%% -> %.2f%%' % (c['topic'][:58], list(c['series'].values()), c['steps_up'], c['ratio'], c['breakout'], 100 * c['share_before'], 100 * c['share_now']))
    if r['top'] and r['top'].get('world_series'): print('   the world on the top one:', list(r['top']['world_series'].values()))
    for c in r.get('set_aside', []): print('   set aside (big teams): %-40s %s small-team %d' % (c['topic'][:40], list(c['series'].values()), c['small_team_papers']))
    op = o['open']; print('OPEN ACCESS', {y: round(100 * v, 1) for y, v in op['open_access'].items()}, 'this year by status', op['this_year'])
    f = o['friendship']
    print('FRIENDS looked at', f['looked_at'], '(busiest', f['busiest'], '+ of the', f['of_those_not_among_the_busiest'], 'with a joint article in each of', f['with_a_joint_article_in_each_of'] + ')',
          '| complete for runs since', f['complete_for_runs_since'], '| rows all older:', f['rows_all_older_than_that'], '| left out', f['left_out'])
    for r in f['rows']: print('   ', r['since'], r['name'], r['country'], r['joint_articles'], '(by count alone: %s)' % r['since_by_count_alone'])
    t = o['travelled']; print('TRAVELLED', t['citing_works'], 'works,', t['no_country'], 'with no country,', t['countries'], 'countries', [(x['country'], x['works']) for x in t['top']], t['far_away'])
    fa = o['fans']; print('FANS eligible', fa['eligible'], 'asked', fa['asked'], 'top is abroad', fa['top_is_abroad'])
    print('   admirer', fa['secret_admirer'] and (fa['secret_admirer']['name'], fa['secret_admirer']['rank_abroad']), '| larger', fa['abroad_larger'] and (fa['abroad_larger']['name'], round(fa['abroad_larger']['share'], 4)))
    for grp in ('abroad', 'home'):
        for r in fa[grp]: print('   ', grp, '%.1f%% %d of %d (ceiling %d)' % (100 * r['share'], r['citing'], r['papers'], r['ceiling']), r['name'], r['country'])
    tw = o['twin']; print('TWIN pool', tw['pool'], 'others', tw['others'], tw['twin']['name'], round(tw['twin']['overlap'], 4), 'mutual', tw['mutual'], 'their twin', tw['twins_own_twin']['name'], round(tw['twins_own_twin']['overlap'], 4))
    print('   next', [(x['name'], x['country'], round(x['overlap'], 4)) for x in tw['next']], 'abroad', tw['closest_abroad'] and (tw['closest_abroad']['name'], round(tw['closest_abroad']['overlap'], 4)))
    d = o['deep_cuts']; print('DEEP found', d['found'], 'oldest', d['oldest'])
    for r in d['more']: print('   ', r['year'], r['title'][:80], '|', r['source'])
    print('   skipped', [(x['year'], x['title'][:30], x['why']) for x in d['skipped']])
