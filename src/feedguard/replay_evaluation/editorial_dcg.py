from math import fsum, log2
from .contracts import Quality


def available_labels(docket, surface, at):
    evidence = {}
    for row in docket:
        grade = row['grade']
        if row['surface'] != surface or row['valid'] > at:
            continue
        if type(grade) is not int or not 0 <= grade <= 3:
            raise ValueError('相关性标注须为 0 到 3')
        key = row['article']
        previous = evidence.get(key)
        if previous is None or previous[0] < row['valid']:
            evidence[key] = row['valid'], grade
        elif previous[0] == row['valid'] and previous[1] != grade:
            raise ValueError('同时间的相关性标注冲突')
    return {key:value[1] for key,value in evidence.items()}


def gain(grades):
    return fsum((2**grade-1)/log2(slot+2) for slot,grade in enumerate(grades))


def evaluate(ordered, available, grades, limit):
    pool = {item['id'] for item in available}
    if limit < 1:
        raise ValueError('回放位置数至少为 1')
    chosen = ordered[:limit]
    if any(item['id'] not in pool for item in chosen):
        raise ValueError('评估首屏含原始准入区域外的稿件')
    labels = [grades.get(item['id'],0) for item in chosen]
    ideal = sorted((grade for key,grade in grades.items() if key in pool),reverse=True)[:limit]
    return Quality(gain(labels),gain(ideal),sum(item['id'] in grades for item in chosen),len(chosen))


def repeated(items):
    return len(items) - len({item['group'] for item in items})


def ranking_transition(fresh, raw, at):
    prior = {item['id']: seat for seat,item in enumerate(raw[:at],1)}
    current = {item['id']: seat for seat,item in enumerate(fresh[:at],1)}
    entered, removed, moves = [], [], []
    for identity, seat in current.items():
        old = prior.get(identity)
        if old is None:
            entered.append(identity)
        elif old != seat:
            moves.append({'id':identity,'old':old,'new':seat})
    for identity in prior:
        if identity not in current:
            removed.append(identity)
    return {'gained':entered,'dropped':removed,'moved':moves}


def paired_gain(primary, secondary):
    left, right = primary.ndcg, secondary.ndcg
    if left is None or right is None:
        return '—'
    return round(left - right, 6)
