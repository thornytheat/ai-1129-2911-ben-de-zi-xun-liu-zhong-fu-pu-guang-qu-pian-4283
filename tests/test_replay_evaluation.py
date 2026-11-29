import pytest
from feedguard.replay_evaluation.editorial_dcg import available_labels, evaluate, gain, paired_gain, repeated

A=dict(id='A',group='G')
B=dict(id='B',group='G')
C=dict(id='C',group='H')


def test_no_positive_judgments_reports_na():
    # TRAP-43
    judgment=evaluate([A],[A],{'A':0},1)
    assert judgment.ndcg is None and judgment.verdict=='没有可评估正例'


def test_reference_discounted_gain():
    assert gain([3,1,0])==pytest.approx(7+1/1.584962500721156)


def test_ideal_compared_to_original_candidate_pool():
    strong=evaluate([C,A],[A,B,C],{'A':2,'C':3},2)
    weak=evaluate([A,B],[A,B,C],{'A':2,'C':3},2)
    assert strong.ndcg==1 and paired_gain(strong,weak)>0


def test_scoped_review_timestamp():
    record=dict(article='A',surface='甲',valid=10,grade=3)
    assert available_labels([record], '甲', 9)=={}
    assert available_labels([record], '乙', 10)=={}


def test_unavailable_item_violates_evaluation():
    with pytest.raises(ValueError, match='原始准入'):
        evaluate([A],[B],{},1)


def test_duplicate_group_incidence():
    assert repeated([A,B,C])==1 and repeated([A,C])==0
