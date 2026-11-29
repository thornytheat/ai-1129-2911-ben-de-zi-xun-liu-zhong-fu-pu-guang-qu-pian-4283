import pytest
from feedguard.impression_debias.contracts import Evidence
from feedguard.impression_debias.editorial_signal import propensities, score_article, weighted_events

EDITION=dict(surface='首页',asof=50,cooldown=90,priority=['交通'])
EVENT=dict(id='E',article='A',minute=45,surface='首页',position=4,clicked=True)
CURVE={1:1,4:.1}


def test_after_cutoff_click_cannot_change_rank():
    # TRAP-42
    delayed=EVENT | {'id':'F','minute':51}
    assert weighted_events([EVENT],CURVE,EDITION,['A'])[0]==weighted_events([EVENT,delayed],CURVE,EDITION,['A'])[0]


def test_lower_position_click_restored():
    # TRAP-50
    head=EVENT | {'id':'F','position':1,'clicked':False}
    source=weighted_events([head,EVENT],CURVE,EDITION,['A'])[0]['A']
    assert source==Evidence(4,5,2) and source.estimate()==.5


def test_unrelated_edition_does_not_change_scores():
    # TRAP-53
    foreign=EVENT | {'id':'F','surface':'异地'}
    a=weighted_events([EVENT],CURVE,EDITION,['A'])[0]['A']
    b=weighted_events([EVENT,foreign],CURVE,EDITION,['A'])[0]['A']
    candidate=dict(id='A',live=20,topic='民生')
    assert score_article(candidate,a,EDITION)==score_article(candidate,b,EDITION)


def test_zero_coverage_prior_explicit():
    assert Evidence(0,0,0).estimate()==.2


def test_position_probability_must_be_positive():
    with pytest.raises(ValueError,match='非法'):
        propensities({'1':0})


def test_conflicting_replayed_event_fails():
    with pytest.raises(ValueError,match='冲突'):
        weighted_events([EVENT, EVENT | {'clicked':False}],CURVE,EDITION,['A'])
