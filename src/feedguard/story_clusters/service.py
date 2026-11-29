from .wire_groups import by_group, partition


def run(case, previous):
    cutoff = previous['edition_request']['edition']['asof']
    visible = [article for article in case['articles'] if article['live'] <= cutoff]
    mapping, links = partition(visible)
    collected = by_group(mapping)
    sections = []
    for identifier, members in collected.items():
        if len(members) < 2:
            continue
        proof = {link['reason'] for link in links if link['left'] in members}
        sections.append({'id': identifier, 'title': '、'.join(members),
                         'detail': '、'.join(sorted(proof)), 'value': len(members)})
    grouped = sum(len(members) for members in collected.values() if len(members) > 1)
    return {'article_groups': mapping, 'links': links, 'group_sizes': {key:len(group) for key,group in collected.items()},
            'summary': '已归并同期同栏转载与关键词近重复',
            'metrics': {'可见稿件': len(visible), '独立稿簇': len(collected), '重复组': len(sections), '同簇稿件': grouped},
            'rows': sections}
