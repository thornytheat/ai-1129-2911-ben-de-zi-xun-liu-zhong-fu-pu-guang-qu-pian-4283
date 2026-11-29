from .contracts import Agenda


def value_for_slot(item, agenda):
    editorial_score = item['score']
    topic_penalty = .035 * agenda.topics[item['topic']]
    source_penalty = .025 * agenda.publishers[item['publisher']]
    return editorial_score - topic_penalty - source_penalty


def compose_slate(candidates, edition):
    slate = Agenda(edition['topic_limit'], max(1,min(2,(edition['k']+1)//2)))
    leftovers = {item['id']:item for item in candidates}
    if len(leftovers) != len(candidates):
        raise ValueError('同稿号重复进入推荐')
    while leftovers and len(slate.chosen) < edition['k']:
        valid = [item for item in leftovers.values() if slate.block(item) is None]
        if not valid:
            break
        missing_quota = edition['reserve'] - sum(item['topic'] in edition['priority'] for item in slate.chosen)
        prioritized = [item for item in valid if item['topic'] in edition['priority']]
        should_reserve = missing_quota > 0 and len(slate.chosen) < edition['reserve'] and bool(prioritized)
        considered = prioritized if should_reserve else valid
        next_article = min(considered, key=lambda item:(-value_for_slot(item,slate),item['id']))
        del leftovers[next_article['id']]
        stage = '服务栏目保量' if should_reserve else '扣除同栏与同源覆盖后优先'
        slate.add(next_article | {'slot':len(slate.chosen)+1, 'reason':stage})
    withheld = {key:slate.block(row) or '首屏名额用完' for key,row in leftovers.items()}
    return slate, withheld


def quota_audit(slate, recommended, edition):
    protected = sum(row['topic'] in edition['priority'] for row in slate.chosen)
    shortfall = max(0, edition['reserve'] - protected)
    reasons = []
    if shortfall:
        candidates = [row for row in recommended if row['topic'] in edition['priority']]
        domains = {row['group'] for row in candidates}
        if len(domains) < edition['reserve']:
            reasons.append('独立服务稿簇不足')
        for item in candidates:
            if item['group'] in slate.clusters:
                continue
            obstacle = slate.block(item)
            if obstacle and obstacle not in reasons:
                reasons.append(obstacle)
        if not reasons:
            reasons.append('版位目标已用完')
    return {'reserved':edition['reserve'],'realized':protected,'missing':shortfall,'causes':reasons}


def validate_slate(slate):
    if len(slate.chosen) != len(slate.clusters):
        raise ValueError('首屏重复占用了同一稿簇')
    if any(total > slate.topic_cap for total in slate.topics.values()):
        raise ValueError('首屏违反栏目配额')
    if any(total > slate.publisher_cap for total in slate.publishers.values()):
        raise ValueError('首屏违反来源配额')


def allocation_rows(slate):
    return [{'id':item['id'],'title':item['title'], 'value':item['score'],
             'detail':f"第 {item['slot']} 位 · {item['topic']} · {item['reason']}"} for item in slate.chosen]
