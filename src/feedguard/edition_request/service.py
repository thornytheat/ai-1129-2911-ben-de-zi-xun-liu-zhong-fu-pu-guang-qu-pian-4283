from dataclasses import asdict
from .edition import request_ticket, strategy_flags, summarize, traffic_context


def run(case, previous):
    demand = request_ticket(case['query'])
    if demand.surface.endswith('首页'):
        service = '首页频道已登记'
    else:
        service = '独立栏目频道已登记'
    calendar = traffic_context(demand)
    return {'traffic_clock': calendar, 'strategy': strategy_flags(demand), 'edition': asdict(demand) | {'topic_limit': demand.topic_limit, 'reserve': demand.service_reserve},
            'summary': service, 'metrics': {'首屏目标': demand.k, '已读稿': len(demand.exclude),
                                           '服务占位': demand.service_reserve, '同栏目上限': demand.topic_limit,
                                           '下一复核分钟': calendar['next_refresh']},
            'rows': summarize(demand)}
