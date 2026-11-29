from dataclasses import dataclass


@dataclass(frozen=True)
class Quality:
    dcg: float
    ideal: float
    judged: int
    denominator: int

    @property
    def ndcg(self):
        return self.dcg / self.ideal if self.ideal > 0 else None

    @property
    def coverage(self):
        return self.judged / self.denominator if self.denominator > 0 else None

    @property
    def verdict(self):
        if self.ndcg is None:
            return '没有可评估正例'
        if self.coverage is not None and self.coverage < .5:
            return '人工标注覆盖不足'
        return '已核对人工相关性'
