from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Evidence:
    click: float
    seen: float
    observations: int

    def estimate(self, alpha=1, beta=4):
        if alpha <= 0 or beta <= 0:
            raise ValueError('平滑先验须为正')
        return (self.click + alpha) / (self.seen + alpha + beta)

    def update(self, weight, clicked):
        if not isfinite(weight) or weight <= 0 or type(clicked) is not bool:
            raise ValueError('曝光权重或点击标识无效')
        newly_clicked = self.click + (weight if clicked else 0)
        return Evidence(newly_clicked, self.seen + weight, self.observations + 1)
