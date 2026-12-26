from dataclasses import dataclass
from .common import require_id, require_text


@dataclass(frozen=True)
class AgentDescriptor:
    """Read-only normalized view; `None` means the registry did not state a value."""
    component_id: str
    logical_id: str
    name: str
    description: str | None
    category: str | None
    capabilities: tuple[str, ...] | None
    supported_platforms: tuple[str, ...] | None
    required_skills: tuple[str, ...] | None
    dependencies: tuple[dict, ...] | None
    source: str | None
    version: str | None
    trust_state: str | None
    security_state: str | None
    compatibility_state: str | None

    def __post_init__(self):
        for key in ("component_id", "logical_id", "name"): require_id(getattr(self, key), key)
        for key in ("description", "category", "source", "version", "trust_state", "security_state", "compatibility_state"):
            value = getattr(self, key)
            if value is not None: require_text(value, key, allow_empty=(key == "description"))
        for key in ("capabilities", "supported_platforms", "required_skills"):
            value = getattr(self, key)
            if value is not None and (not isinstance(value, tuple) or not all(isinstance(item, str) and item.strip() for item in value)): raise ValueError(f"{key} must be a tuple of non-empty strings or None")
        if self.dependencies is not None and not isinstance(self.dependencies, tuple): raise ValueError("dependencies must be a tuple or None")
