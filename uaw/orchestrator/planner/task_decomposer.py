from abc import ABC, abstractmethod
from uaw.orchestrator.models import Task


class TaskDecomposer(ABC):
    """Provider boundary; implementations must disclose whether output is heuristic or model-backed."""
    provider_name = "unspecified"
    @abstractmethod
    def decompose(self, workflow_id: str, user_request: str) -> list[Task]: ...
