from dataclasses import dataclass


@dataclass(frozen=True)
class Edition:
    surface: str
    district: str
    asof: int
    k: int
    exclude: tuple[str, ...]
    priority: tuple[str, ...]
    cooldown: int

    @property
    def topic_limit(self):
        return max(1, (self.k + 1) // 2)

    @property
    def service_reserve(self):
        if self.k < 3 or not self.priority:
            return 0
        return min(2, self.k // 2)
