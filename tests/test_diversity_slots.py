import pytest
from feedguard.diversity_slots.slate_builder import compose_slate, allocation_rows

FIRST=dict(id='A',topic='文化',publisher='来源甲',group='G1',title='读书',score=.5)
SECOND=FIRST | {'id':'B','topic':'民生','publisher':'来源乙','group':'G2','score':.4}
EDITION=dict(k=4,topic_limit=2,reserve=1,priority=['民生'])


def test_slot_reserved_for_service_even_with_lower_score():
    agenda,_=compose_slate([FIRST,SECOND],EDITION)
    assert [item['id'] for item in agenda.chosen]==['B','A']


def test_syndicated_group_never_repeats():
    agenda,dropped=compose_slate([FIRST,FIRST | {'id':'A2'}],EDITION)
    assert len(agenda.chosen)==1 and dropped=={'A2':'同稿簇已展示'}


def test_publisher_cap_preserves_explanation():
    rows=[FIRST | {'id':str(i),'group':str(i),'topic':str(i)} for i in range(3)]
    agenda,dropped=compose_slate(rows,EDITION)
    assert len(agenda.chosen)==2 and list(dropped.values())==['来源达到首屏限制']


def test_topic_cap_does_not_expand_to_fill():
    rows=[FIRST | {'id':str(i),'group':str(i),'publisher':str(i)} for i in range(5)]
    assert len(compose_slate(rows,EDITION)[0].chosen)==2


def test_duplicate_candidate_id_rejected():
    with pytest.raises(ValueError,match='重复'):
        compose_slate([FIRST,FIRST],EDITION)


def test_row_contains_business_allocation_reason():
    slate,_=compose_slate([FIRST,SECOND],EDITION)
    assert '服务栏目保量' in allocation_rows(slate)[0]['detail']
