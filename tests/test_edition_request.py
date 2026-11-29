import pytest
from feedguard.edition_request.edition import request_ticket, label, topic_order
from feedguard.edition_request.service import run

BASE=dict(surface='早报首页',district='南桥',asof=300,k=5,exclude=['A'],priority=['交通'],cooldown=90)


def test_fullwidth_code_normalizes():
    assert label(' Ａ１ ',3)=='A1'


def test_topics_keep_first_occurrence():
    assert topic_order(['交通','健康','交通'],4)==('交通','健康')


def test_zero_positions_rejected():
    with pytest.raises(ValueError,match='k '):
        request_ticket(BASE | {'k':0})


def test_service_slots_reduced_for_small_slate():
    assert request_ticket(BASE | {'k':2}).service_reserve==0


def test_edition_capacity_and_priority():
    result=run({'query':BASE},{})
    assert result['edition']['reserve']==2 and result['edition']['topic_limit']==3


def test_no_exposure_cooldown_default_from_garbage():
    with pytest.raises(ValueError,match='cooldown'):
        request_ticket(BASE | {'cooldown':'90'})
