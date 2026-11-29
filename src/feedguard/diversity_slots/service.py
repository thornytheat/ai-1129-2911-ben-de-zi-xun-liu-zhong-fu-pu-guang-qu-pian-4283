from collections import Counter
from .slate_builder import allocation_rows, compose_slate, quota_audit, validate_slate


def run(case, previous):
    edition = previous['edition_request']['edition']
    options = previous['impression_debias']['scored']
    slate, declined = compose_slate(options, edition)
    attributes = dict(slate.topics), dict(slate.publishers)
    holds = dict(Counter(declined.values()))
    validate_slate(slate)
    reserve = quota_audit(slate, options, edition)
    scheduled = slate.chosen
    return {'slate':scheduled,'declined':declined,'holds':holds,'quota':reserve,
            'categories':attributes[0],'providers':attributes[1],
            'summary':'首屏保留服务稿并记录争议位' if scheduled else '当前可见候选为空',
            'metrics':{'已占位':len(scheduled),'首屏待补':edition['k']-len(scheduled),
                       '栏目覆盖':len(attributes[0]),'来源覆盖':len(attributes[1]),'服务缺位':reserve['missing']},
            'rows':allocation_rows(slate)}
