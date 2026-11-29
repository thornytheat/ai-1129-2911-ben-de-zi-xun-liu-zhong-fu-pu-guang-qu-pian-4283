from .editorial_signal import diagnostic_contrast, propensities, score_article, weighted_events


def run(case, previous):
    available = previous['region_inventory']['available']
    edition = previous['edition_request']['edition']
    ids = [article['id'] for article in available]
    curve = propensities(case['position_rates'])
    evidence, skipped = weighted_events(case['events'],curve,edition,ids)
    scored = [score_article(item,evidence[item['id']],edition) for item in available]
    scored.sort(key=lambda item:(-item['score'],item['id']))
    observed_ctr = diagnostic_contrast(case['events'],edition,ids,curve)
    reporting = []
    for item in scored:
        confidence = '低样本' if item['n'] < 3 else '历史充分'
        direct = observed_ctr[item['id']]
        observed = '无原始日志' if direct is None else f'原始 CTR {direct:.3f}'
        reporting.append({'id': item['id'], 'title': item['title'], 'value': item['score'],
                          'detail': f"{confidence} · {observed} · 加权曝光 {item['weight']:.2f} · CTR {item['p_click']:.3f}"})
    return {'scored': scored, 'discarded': skipped, 'raw_ctr': observed_ctr, 'summary': '按频道历史位置校正并平滑评分',
            'metrics': {'有日志稿件': sum(value.observations>0 for value in evidence.values()),
                        '真实曝光': sum(value.observations for value in evidence.values()),
                        '迟到日志': skipped['迟到点击'], '缺少样本': sum(item['n']<3 for item in scored)}, 'rows': reporting}
