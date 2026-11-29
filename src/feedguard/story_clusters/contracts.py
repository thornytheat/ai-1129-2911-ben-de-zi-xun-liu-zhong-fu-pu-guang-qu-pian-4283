from dataclasses import dataclass
from unicodedata import normalize


@dataclass(frozen=True)
class Story:
    key: str
    topic: str
    district: str
    live: int
    wire: str
    tags: frozenset[str]

    @classmethod
    def capture(cls, value):
        key = value['id']
        if not key or not value['topic']:
            raise ValueError('稿号或标签归属为空')
        tags = frozenset(normalize('NFKC', token).strip().casefold()
                         for token in value['tokens'] if token.strip())
        return cls(key, value['topic'], value['district'], value['live'], value.get('wire',''), tags)

    def scope(self, other):
        return self.district == other.district or '全市' in (self.district, other.district)
