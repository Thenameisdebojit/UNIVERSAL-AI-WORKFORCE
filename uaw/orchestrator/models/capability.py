from dataclasses import dataclass
from .common import require_id, require_text


@dataclass(frozen=True)
class Capability:
    capability_id: str
    name: str
    description: str | None = None
    keywords: tuple[str, ...] = ()
    required: bool = True
    priority: int = 0

    def __post_init__(self):
        require_id(self.capability_id, "capability_id"); require_text(self.name, "name")
        if self.description is not None: require_text(self.description, "description", allow_empty=True)
        if not isinstance(self.keywords, tuple) or not all(isinstance(item, str) for item in self.keywords): raise ValueError("keywords must be a tuple of strings")
        if not isinstance(self.required, bool): raise ValueError("required must be boolean")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int) or not 0 <= self.priority <= 100: raise ValueError("priority must be an integer from 0 to 100")
