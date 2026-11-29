from dataclasses import dataclass


@dataclass(frozen=True)
class Publication:
    id: str
    title: str
    district: str
    topic: str
    publisher: str
    live: int
    expire: int

    @classmethod
    def from_record(cls, raw):
        item = cls(**{name:raw[name] for name in cls.__dataclass_fields__})
        if not all((item.id,item.title,item.publisher,item.topic,item.district)):
            raise ValueError('稿件缺少展示属性')
        if item.live >= item.expire:
            raise ValueError('稿件撤下时刻必须晚于上线')
        return item

    def is_local(self, target):
        return self.district in (target, '全市')
