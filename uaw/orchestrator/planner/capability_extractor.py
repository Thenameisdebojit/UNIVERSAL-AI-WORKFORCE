from abc import ABC, abstractmethod
from uaw.orchestrator.models import Capability, Task


class CapabilityExtractor(ABC):
    @abstractmethod
    def extract(self, task: Task, user_request: str) -> list[Capability]: ...


class NoCapabilityInference(CapabilityExtractor):
    """Safe default: returns no inferred capabilities while registry metadata is sparse."""
    def extract(self, task: Task, user_request: str) -> list[Capability]: return []
