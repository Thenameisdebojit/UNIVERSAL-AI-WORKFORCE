from dataclasses import dataclass
from uaw.orchestrator.models import AgentDescriptor, Task


@dataclass(frozen=True)
class RankingInput:
    task: Task
    agent: AgentDescriptor
    capability_match: str = "UNKNOWN"
    task_relevance: str = "UNKNOWN"
    platform_compatibility: str = "UNKNOWN"
    dependency_availability: str = "UNKNOWN"
    provenance: str = "UNKNOWN"
    integrity: str = "UNKNOWN"
    trust_security: str = "UNKNOWN"

