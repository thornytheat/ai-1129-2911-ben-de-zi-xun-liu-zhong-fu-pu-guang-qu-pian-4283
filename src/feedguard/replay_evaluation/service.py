from .editorial_dcg import available_labels, evaluate, paired_gain, ranking_transition, repeated


def run(case, previous):
    shortlist = previous['diversity_slots']['slate']
    raw = previous['impression_debias']['scored']
    edition = previous['edition_request']['edition']
    labels = available_labels(case['judgments'],edition['surface'],edition['asof'])
    k = edition['k']
    final_quality = evaluate(shortlist, raw, labels, k)
    raw_quality = evaluate(raw, raw, labels, k)
    raw_duplicates = repeated(raw[:k])
    change = ranking_transition(shortlist, raw, k)
    if repeated(shortlist):
        raise ValueError('最终首屏仍有相同稿簇')
    metrics = {'人工标注': final_quality.judged, '原排序重复': raw_duplicates,
               '多样性 NDCG': round(final_quality.ndcg,6) if final_quality.ndcg is not None else '—',
               '相对 NDCG': paired_gain(final_quality, raw_quality), '新增展示': len(change['gained'])}
    records = [{'id':item['id'],'title':item['title'],'value':item['score'],
                'detail': f"{item['topic']} · 第 {item['slot']} 位 · 审稿 {'未评' if item['id'] not in labels else labels[item['id']]}"}
               for item in shortlist]
    return {'summary':final_quality.verdict,'metrics':metrics,'rows':records,'transition':change}
