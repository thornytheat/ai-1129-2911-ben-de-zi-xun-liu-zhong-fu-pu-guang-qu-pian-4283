import pytest
from feedguard.region_inventory.contracts import Publication
from feedguard.region_inventory.published_board import coverage, eligibility, filter_inventory

ITEM=dict(id='N',title='图书馆位置调整',district='南桥',topic='文化',publisher='甲日报',live=10,expire=70)
EDITION=dict(asof=40,district='南桥',exclude=[])


def test_expiration_is_exclusive():
    # TRAP-24
    p=Publication.from_record(ITEM)
    assert eligibility(p,EDITION | {'asof':70},'N',set())=='已撤下'


def test_visibility_includes_first_public_minute():
    assert len(filter_inventory([ITEM],EDITION | {'asof':10},{})[0])==1


def test_citywide_item_matches_district():
    assert len(filter_inventory([ITEM | {'district':'全市'}],EDITION, {})[0])==1


def test_foreign_district_is_not_fallback():
    assert filter_inventory([ITEM | {'district':'北岸'}],EDITION,{})[1]=={'N':'不属本片区'}


def test_read_syndication_excludes_entire_cluster():
    assert filter_inventory([ITEM],EDITION | {'exclude':['READ']},{'READ':'K','N':'K'})[1]=={'N':'同稿簇已读'}


def test_reversed_publication_window_invalid():
    with pytest.raises(ValueError,match='撤下'):
        filter_inventory([ITEM | {'live':85}],EDITION,{})
