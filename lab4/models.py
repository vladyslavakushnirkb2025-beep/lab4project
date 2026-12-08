from dataclasses import dataclass, field


@dataclass
class Manufacturer:
    name: str
    country: str
    id: int | None = None


@dataclass
class Technology:
    name: str
    id: int | None = None


@dataclass
class Processor:
    model: str
    cores: int
    frequency_ghz: float
    manufacturer_id: int
    technology_ids: list[int] = field(default_factory=list)
    id: int | None = None
