from itertools import combinations
from .contracts import Story


def jaccard(left, right):
    intersection = len(left & right)
    denominator = len(left | right)
    return intersection / denominator if denominator else 0.0


def relation(left, right, threshold=.58, age_gap=90):
    if left.topic != right.topic or not left.scope(right) or abs(left.live-right.live)>age_gap:
        return None
    if left.wire and left.wire == right.wire:
        return '同一转载编号'
    if jaccard(left.tags, right.tags) >= threshold:
        return '关键字近重复'
    return None


def can_join(members, extra, maximum_span=90):
    all_members = members + extra
    districts = {item.district for item in all_members if item.district != '全市'}
    if len(districts) > 1:
        return False
    if not all_members:
        return False
    arrivals = [item.live for item in all_members]
    if max(arrivals) - min(arrivals) > maximum_span:
        return False
    return True


def partition(rows, threshold=.58):
    items = [Story.capture(row) for row in rows]
    roots = {story.key: story.key for story in items}
    if len(roots) != len(items):
        raise ValueError('重复稿号不能参与聚类')
    def find(key):
        while roots[key] != key:
            roots[key] = roots[roots[key]]
            key = roots[key]
        return key
    members = {item.key:[item] for item in items}
    edges = []
    for left, right in combinations(sorted(items, key=lambda one:one.key), 2):
        reason = relation(left, right, threshold)
        if reason:
            a, b = sorted((find(left.key),find(right.key)))
            if a != b:
                if not can_join(members[a], members[b]):
                    continue
                roots[b] = a
                members[a].extend(members.pop(b))
            edges.append({'left':left.key,'right':right.key,'reason':reason})
    return {key:find(key) for key in sorted(roots)}, edges


def by_group(cluster_map):
    groups = {}
    for article, group in cluster_map.items():
        groups.setdefault(group, []).append(article)
    return groups
