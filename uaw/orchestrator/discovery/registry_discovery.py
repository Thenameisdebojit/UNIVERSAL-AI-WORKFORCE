"""Read-only normalization of canonical agent registry records."""
from uaw.orchestrator.models import AgentDescriptor
from .agent_catalog import AgentCatalog


class RegistryDiscoveryError(ValueError): pass


def _string_tuple(value):
    if isinstance(value, str): return (value,) if value.strip() else ()
    if isinstance(value, list) and all(isinstance(item, str) for item in value): return tuple(value)
    return None


def _compatibility_state(value):
    if not isinstance(value, dict) or not value: return None
    states = [str(item.get("status")) for item in value.values() if isinstance(item, dict) and item.get("status")]
    if not states: return "UNKNOWN"
    if "BLOCKED" in states: return "BLOCKED"
    if all(item == "PASS" for item in states): return "PASS"
    if all(item == "UNVERIFIED" for item in states): return "UNVERIFIED"
    return "PARTIAL_OR_UNKNOWN"


class RegistryDiscovery:
    def __init__(self, records): self._records = records

    def discover(self):
        normalized = []
        seen = set()
        for row in self._records:
            if not isinstance(row, dict) or row.get("type") != "agents": continue
            physical = row.get("id")
            if not isinstance(physical, str) or not physical: raise RegistryDiscoveryError("agent record has no physical component ID")
            if physical in seen: raise RegistryDiscoveryError(f"duplicate physical agent ID: {physical}")
            seen.add(physical)
            original = row.get("original_metadata") if isinstance(row.get("original_metadata"), dict) else {}
            def explicit(key):
                value = row.get(key) if key in row else original.get(key)
                if value is None and key == "supported_platforms": value = original.get("platforms")
                return _string_tuple(value)
            version = row.get("version") if isinstance(row.get("version"), str) else None
            provenance = row.get("provenance") if isinstance(row.get("provenance"), dict) else {}
            security = row.get("security") if isinstance(row.get("security"), dict) else {}
            normalized.append(AgentDescriptor(
                component_id=physical, logical_id=row.get("logical_id"), name=row.get("name"), description=row.get("description"), category=row.get("category"),
                capabilities=explicit("capabilities"), supported_platforms=explicit("supported_platforms"), required_skills=explicit("required_skills"),
                dependencies=tuple(row["dependencies"]) if isinstance(row.get("dependencies"), list) else None,
                source=provenance.get("source_repository") if isinstance(provenance.get("source_repository"), str) else None,
                version=version, trust_state=security.get("trust_state") if isinstance(security.get("trust_state"), str) else None,
                security_state=security.get("status") if isinstance(security.get("status"), str) else None,
                compatibility_state=_compatibility_state(row.get("compatibility"))))
        try: return AgentCatalog(normalized).list()
        except ValueError as exc: raise RegistryDiscoveryError(str(exc)) from exc
