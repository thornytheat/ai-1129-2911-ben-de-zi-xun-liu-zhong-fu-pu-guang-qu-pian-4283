# 工程深度 · 本地资讯流重复与曝光去偏

- 领域：AI/ML - 搜索与推荐
- 规模：小型

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 资讯投放条件 | 设置频道、首屏大小与已读回避 | `feedguard.edition_request.service.run` | `src/feedguard/edition_request/contracts.py` `src/feedguard/edition_request/edition.py` `src/feedguard/edition_request/service.py` | `tests/test_edition_request.py` |
| M2 稿件近重复组 | 识别转载与同事件改写 | `feedguard.story_clusters.service.run` | `src/feedguard/story_clusters/contracts.py` `src/feedguard/story_clusters/wire_groups.py` `src/feedguard/story_clusters/service.py` | `tests/test_story_clusters.py` |
| M3 属地和有效期召回 | 保留近期可展示且未读的区域稿 | `feedguard.region_inventory.service.run` | `src/feedguard/region_inventory/contracts.py` `src/feedguard/region_inventory/published_board.py` `src/feedguard/region_inventory/service.py` | `tests/test_region_inventory.py` |
| M4 曝光偏差修正 | 按位置倾向修正点击并记录低样本信号 | `feedguard.impression_debias.service.run` | `src/feedguard/impression_debias/contracts.py` `src/feedguard/impression_debias/editorial_signal.py` `src/feedguard/impression_debias/service.py` | `tests/test_impression_debias.py` |
| M5 首页多样性占位 | 兼顾服务栏和来源配额，压制同簇曝光 | `feedguard.diversity_slots.service.run` | `src/feedguard/diversity_slots/contracts.py` `src/feedguard/diversity_slots/slate_builder.py` `src/feedguard/diversity_slots/service.py` | `tests/test_diversity_slots.py` |
| M6 首屏质量回放 | 对照原始排序、人工相关性和重复冲突 | `feedguard.replay_evaluation.service.run` | `src/feedguard/replay_evaluation/contracts.py` `src/feedguard/replay_evaluation/editorial_dcg.py` `src/feedguard/replay_evaluation/service.py` | `tests/test_replay_evaluation.py` |

## 陷阱登记

| 编号 | 现象 | 错误结果 | 处理方式 | 位置 | 测试 |
|---|---|---|---|---|---|
| TRAP-19 | 转载编号被不同栏目复用 | 跨栏目误压制 | 每个新闻簇核实主题域 | `src/feedguard/story_clusters/wire_groups.py` | `tests/test_story_clusters.py::test_reused_wire_wrong_topic_does_not_combine` |
| TRAP-24 | 资讯在整分钟到达退场时间 | 首页仍曝光失效内容 | 时效采用左闭右开 | `src/feedguard/region_inventory/published_board.py` | `tests/test_region_inventory.py::test_expiration_is_exclusive` |
| TRAP-42 | 迟到点击在历史重放出现 | 离线高估历史点击质量 | 仅使用实际到达时刻不晚于决策的曝光批次 | `src/feedguard/impression_debias/editorial_signal.py` | `tests/test_impression_debias.py::test_after_cutoff_click_cannot_change_rank` |
| TRAP-50 | 低位曝光观察到的点击样本少 | 原始点击率低估下位内容 | 以裁剪逆曝光倾向重加权点击及未点击 | `src/feedguard/impression_debias/editorial_signal.py` | `tests/test_impression_debias.py::test_lower_position_click_restored` |
| TRAP-53 | 混入其他地区频道日志 | 小样本点击率跨批变化 | 分频道处理与独立平滑 | `src/feedguard/impression_debias/editorial_signal.py` | `tests/test_impression_debias.py::test_unrelated_edition_does_not_change_scores` |
| TRAP-43 | 审稿标注全部零分 | NDCG 分母为零或误判满分 | 明确缺少可评估正例 | `src/feedguard/replay_evaluation/editorial_dcg.py` | `tests/test_replay_evaluation.py::test_no_positive_judgments_reports_na` |

## 对账

逐阶段记录候选或拦截原因，最终结果与规则版本、请求时间和来源单据一起阅读。
