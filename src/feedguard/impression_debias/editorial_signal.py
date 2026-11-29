from math import isfinite
from .contracts import Evidence


def propensities(raw):
    curve = {int(position):value for position, value in raw.items()}
    if any(rank < 1 or not isfinite(value) or not 0 < value <= 1 for rank,value in curve.items()):
        raise ValueError('曝光位置表含非法概率')
    return curve


def weighted_events(events, curve, edition, article_ids, cap=4):
    counts = {key:Evidence(0,0,0) for key in article_ids}
    observed, dropped = {}, {'其他频道':0,'迟到点击':0,'未标位置':0,'重放':0}
    for event in events:
        if event['article'] not in counts or event['surface'] != edition['surface']:
            dropped['其他频道'] += 1
            continue
        if event['minute'] > edition['asof']:
            dropped['迟到点击'] += 1
            continue
        if event['position'] not in curve:
            dropped['未标位置'] += 1
            continue
        if event['id'] in observed:
            if observed[event['id']] != event:
                raise ValueError('曝光编号重复且内容冲突')
            dropped['重放'] += 1
            continue
        observed[event['id']] = event
        article = event['article']
        weight = min(cap,1 / curve[event['position']])
        counts[article] = counts[article].update(weight, event['clicked'])
    return counts, dropped


def diagnostic_contrast(events, edition, article_ids, allowed_positions):
    real = {key:[0,0] for key in article_ids}
    single_event = set()
    for exposure in events:
        code = exposure['article']
        if code not in real or exposure['surface'] != edition['surface']:
            continue
        if exposure['minute'] > edition['asof'] or exposure['position'] not in allowed_positions:
            continue
        identity = exposure['id']
        if identity in single_event:
            continue
        single_event.add(identity)
        real[code][1] += 1
        real[code][0] += int(exposure['clicked'])
    return {key: round(click / total, 6) if total else None for key,(click,total) in real.items()}


def score_article(item, evidence, edition):
    stale = max(0,edition['asof'] - item['live'])
    freshness = .5 ** (stale / edition['cooldown'])
    preferred = item['topic'] in edition['priority']
    click_rate = evidence.estimate()
    score = click_rate * .8 + freshness * .15 + .05 * preferred
    return item | {'score': round(score,9), 'p_click':round(click_rate,9),
                   'freshness':round(freshness,9), 'n':evidence.observations,
                   'weight': round(evidence.seen,5)}
