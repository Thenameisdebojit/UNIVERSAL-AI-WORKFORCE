from uaw.orchestrator.models import AgentDescriptor


class AgentCatalog:
    """Ephemeral index rebuilt from canonical records for one read-only operation."""
    def __init__(self, agents):
        self._by_id = {}
        for agent in agents:
            if agent.component_id in self._by_id: raise ValueError(f"duplicate physical agent ID: {agent.component_id}")
            self._by_id[agent.component_id] = agent

    def get(self, component_id): return self._by_id.get(component_id)
    def list(self): return [self._by_id[key] for key in sorted(self._by_id)]
