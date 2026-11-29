import pytest
from feedguard.story_clusters.contracts import Story
from feedguard.story_clusters.wire_groups import by_group, jaccard, partition, relation

ROW=dict(id='A',topic='文化',district='南桥',live=100,wire='T1',tokens=['书店','阅读'])


def test_reused_wire_wrong_topic_does_not_combine():
    # TRAP-19
    assert relation(Story.capture(ROW),Story.capture(ROW | {'id':'B','topic':'交通'})) is None


def test_linking_is_permutation_stable():
    rows=[ROW,ROW | {'id':'B'},ROW | {'id':'C','wire':'','topic':'健康'}]
    assert partition(rows)==partition(rows[::-1])


def test_overlap_can_fuse_without_wire_id():
    duplicate=ROW | {'id':'B','wire':'','tokens':['书店','阅读','开馆']}
    assert partition([ROW,duplicate])[0]=={'A':'A','B':'A'}


def test_empty_tags_do_not_look_identical():
    assert jaccard(set(),set())==0


def test_outdated_article_not_fused_with_new_story():
    assert relation(Story.capture(ROW),Story.capture(ROW | {'id':'B','live':191})) is None


def test_duplicate_id_is_rejected():
    with pytest.raises(ValueError,match='稿号'):
        partition([ROW,ROW])


def test_citywide_wire_does_not_bridge_two_different_districts():
    articles=[ROW, ROW | {'id':'B','district':'全市'}, ROW | {'id':'C','district':'北岸'}]
    assert partition(articles)[0]=={'A':'A','B':'A','C':'C'}
