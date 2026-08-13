from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)