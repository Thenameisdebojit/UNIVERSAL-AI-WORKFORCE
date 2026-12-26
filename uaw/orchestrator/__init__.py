"""Safe, registry-backed orchestrator foundation. Agent execution is disabled by default."""

from .core.orchestrator import Orchestrator
from .discovery.registry_discovery import RegistryDiscovery

__all__ = ["Orchestrator", "RegistryDiscovery"]
