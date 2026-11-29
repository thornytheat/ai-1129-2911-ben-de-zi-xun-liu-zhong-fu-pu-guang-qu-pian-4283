"""按业务依赖顺序执行本工程各子包。"""
from .presentation import display_stage, seal
from .scenarios import select
from .edition_request.service import run as edition_request
from .story_clusters.service import run as story_clusters
from .region_inventory.service import run as region_inventory
from .impression_debias.service import run as impression_debias
from .diversity_slots.service import run as diversity_slots
from .replay_evaluation.service import run as replay_evaluation

NAME = '本地资讯流重复与曝光去偏'
STAGES = (
    ('edition_request', '地区版面', edition_request),
    ('story_clusters', '事件聚类', story_clusters),
    ('region_inventory', '区域供给', region_inventory),
    ('impression_debias', '曝光校正', impression_debias),
    ('diversity_slots', '多样性排位', diversity_slots),
    ('replay_evaluation', '回放评估', replay_evaluation),
)


def replay(identifier: str) -> dict:
    case = select(identifier)
    outputs = {}
    public = []
    for key, label, operate in STAGES:
        calculated = operate(case, outputs)
        public.append(display_stage(key, label, calculated))
        outputs[key] = calculated
    query = case['query']
    result = {'project': NAME, 'scenario': {'id': identifier, 'label': query['label']},
              'stages': public}
    result['digest'] = seal(result)
    return result
