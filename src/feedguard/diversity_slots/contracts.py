from dataclasses import dataclass, field
from collections import Counter


@dataclass
class Agenda:
    topic_cap: int
    publisher_cap: int
    chosen: list = field(default_factory=list)
    clusters: set = field(default_factory=set)
    topics: Counter = field(default_factory=Counter)
    publishers: Counter = field(default_factory=Counter)

    def add(self, item):
        self.chosen.append(item)
        self.clusters.add(item['group'])
        self.topics[item['topic']] += 1
        self.publishers[item['publisher']] += 1

    def block(self, item):
        if item['group'] in self.clusters:
            return '同稿簇已展示'
        if self.topics[item['topic']] >= self.topic_cap:
            return '栏目超过配置配额'
        if self.publishers[item['publisher']] >= self.publisher_cap:
            return '来源达到首屏限制'
        return None
