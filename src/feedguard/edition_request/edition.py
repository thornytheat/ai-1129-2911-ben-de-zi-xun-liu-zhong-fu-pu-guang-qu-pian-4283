from unicodedata import normalize
from .contracts import Edition


def label(value, limit):
    if not isinstance(value, str):
        raise ValueError('频道和标签必须为文本')
    compact = ' '.join(normalize('NFKC', value).split())
    if not 1 <= len(compact) <= limit:
        raise ValueError('频道或标签缺失、超长')
    return compact


def topic_order(values, limit):
    if not isinstance(values, list) or len(values) > limit:
        raise ValueError('受控标签列表长度不合法')
    normalized = [label(value, 30) for value in values]
    return tuple(dict.fromkeys(normalized))


def ranged(request, key, low, high):
    raw = request[key]
    if type(raw) is not int or not low <= raw <= high:
        raise ValueError(f'{key} 应在 {low}–{high} 内')
    return raw


def request_ticket(payload):
    return Edition(
        surface=label(payload['surface'], 40),
        district=label(payload['district'], 20),
        asof=ranged(payload, 'asof', 0, 1440),
        k=ranged(payload, 'k', 1, 10),
        exclude=topic_order(payload['exclude'], 100),
        priority=topic_order(payload['priority'], 8),
        cooldown=ranged(payload, 'cooldown', 10, 360),
    )


def traffic_context(request):
    if request.asof < 7 * 60:
        shift = '晨间'
    elif request.asof < 12 * 60:
        shift = '午间'
    elif request.asof < 19 * 60:
        shift = '日间'
    else:
        shift = '夜间'
    remaining = max(0, 1440 - request.asof)
    horizon = min(request.cooldown, remaining)
    return {'shift': shift, 'decay_horizon': horizon, 'next_refresh': request.asof + horizon}


def strategy_flags(request):
    result = []
    if request.k <= 2:
        result.append('小频道只约束重复和来源')
    if request.priority and request.service_reserve:
        result.append(f'前 {request.service_reserve} 位优先分给服务栏目')
    if request.exclude:
        result.append('已读状态将扩到整簇')
    if not result:
        result.append('按相关性与时效竞争展位')
    return result


def summarize(request):
    view = [('channel', request.surface, '限指定频道日志', request.district),
            ('priority', '服务栏目', '顺序用于运营核验', '、'.join(request.priority) or '待配置'),
            ('history', '已读稿号', '回避相同稿簇', len(request.exclude)),
            ('decay', '时效衰减', '每周期相关性折半', request.cooldown)]
    return [{'id': key, 'title': title, 'detail': detail, 'value': number} for key,title,detail,number in view]
