from collections import Counter
from .published_board import assert_partition, browse_rows, coverage, editorial_queues, filter_inventory, nonlocal_summary


def run(case, previous):
    edition = previous['edition_request']['edition']
    mapping = previous['story_clusters']['article_groups']
    approved, blocked = filter_inventory(case['articles'], edition, mapping)
    assert_partition(approved, blocked, case['articles'])
    handoff = editorial_queues(approved, edition['cooldown'])
    nonlocal_counts = nonlocal_summary(blocked, case['articles'])
    counts = dict(Counter(blocked.values()))
    reach = coverage(approved)
    upcoming = counts.get('未到上线时刻', 0)
    imminent = min((item['life'] for item in approved), default='—')
    return {'available': approved, 'blocked': blocked, 'holds': counts, 'coverage': reach, 'handoff': handoff, 'nonlocal': nonlocal_counts,
            'summary': '已刷新地理与时效两重候选区间',
            'metrics': {'有效候选': len(approved), '挡除稿件': len(blocked), '尚未上线': upcoming,
                        '覆盖栏目': len(reach['topics']), '最早退场分钟': imminent}, 'rows': browse_rows(approved)}
