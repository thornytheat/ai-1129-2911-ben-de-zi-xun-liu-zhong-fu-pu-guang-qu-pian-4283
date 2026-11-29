# 本地资讯流重复与曝光去偏

给资讯流推荐策略运营复核近重复聚类、逆倾向精排和多样性配额。随包数据为模拟业务记录，可用不同场景对照候选与规则判定。

## 启动与复核

```sh
docker compose up -d --build --wait
```

打开 <http://localhost:18210>，选择业务场景并执行。可按左侧模块还原候选，点击条目查看判定依据，或下载 CSV。数据字段与算法见 [规格](docs/SPEC.md)，测试覆盖见 [边界登记](docs/DEPTH.md)。

```sh
docker compose exec -T app python -m feedguard.cli scenarios
docker compose exec -T app python -m feedguard.cli replay baseline
docker compose exec -T app python -m feedguard.cli replay exception --format csv
docker compose exec -T app python -m pytest -q
docker compose down --remove-orphans
```

`GET /api/scenarios` 列出场景，`GET /api/replay/{id}` 返回各阶段结果与摘要校验值，`GET /api/evidence/{id}` 导出证据，`/docs` 提供接口说明。工作台只读取本地业务数据，回放不改写源记录。
