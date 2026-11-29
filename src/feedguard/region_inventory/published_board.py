from collections import Counter
from dataclasses import asdict
from .contracts import Publication


def eligibility(item, edition, group, opted_out):
    if not item.live <= edition['asof'] < item.expire:
        return '未到上线时刻' if item.live > edition['asof'] else '已撤下'
    if not item.is_local(edition['district']):
        return '不属本片区'
    if group in opted_out:
        return '同稿簇已读'
    return None


def filter_inventory(records, edition, mapping):
    blocked_groups = {mapping.get(key, key) for key in edition['exclude']}
    available, rejected = [], {}
    for record in records:
        item = Publication.from_record(record)
        group = mapping.get(item.id, item.id)
        blocked = eligibility(item, edition, group, blocked_groups)
        if blocked:
            rejected[item.id] = blocked
            continue
        available.append(asdict(item) | {'group':group, 'life': item.expire-edition['asof']})
    available.sort(key=lambda row:(-row['live'], row['id']))
    return available, rejected


def coverage(valid):
    return {'topics': dict(Counter(row['topic'] for row in valid)),
            'districts': dict(Counter(row['district'] for row in valid)),
            'publishers': dict(Counter(row['publisher'] for row in valid))}


def editorial_queues(valid, cadence):
    urgent, routine = [], []
    for item in valid:
        if item['life'] <= cadence:
            urgent.append({'id':item['id'], 'left':item['life'], 'owner':item['publisher']})
        else:
            routine.append(item['id'])
    urgent.sort(key=lambda item: (item['left'], item['id']))
    return {'check_before_refresh': urgent, 'routine': routine}


def nonlocal_summary(blocked, records):
    region_counts = Counter()
    for raw in records:
        if blocked.get(raw['id']) == '不属本片区':
            region_counts[raw['district']] += 1
    return dict(region_counts)


def assert_partition(valid, rejected, originals):
    live_ids = {row['id'] for row in valid}
    rejected_ids = set(rejected)
    original_ids = {row['id'] for row in originals}
    if len(original_ids) != len(originals) or live_ids & rejected_ids:
        raise ValueError('库存草稿编号重复或同时进入两个队列')
    if original_ids != live_ids | rejected_ids:
        raise ValueError('召回、挡除及发布总数不一致')


def browse_rows(valid):
    return [{'id': row['id'], 'title': row['title'], 'detail': f"{row['district']} · {row['topic']} · {row['publisher']}",
             'value': row['life']} for row in valid]
