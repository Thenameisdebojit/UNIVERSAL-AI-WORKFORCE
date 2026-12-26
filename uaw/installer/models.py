"""Transaction states and bounded installation settings."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4


STATES = {"CREATED", "VALIDATING", "DRY_RUN", "BLOCKED", "PREPARING", "COPYING", "VERIFYING", "COMMITTING", "INSTALLED", "SKIPPED", "ROLLING_BACK", "ROLLED_BACK", "FAILED"}
TRANSITIONS = {
    "CREATED": {"VALIDATING", "FAILED"},
    "VALIDATING": {"DRY_RUN", "BLOCKED", "PREPARING", "SKIPPED", "FAILED"},
    "PREPARING": {"COPYING", "ROLLING_BACK", "FAILED"},
    "COPYING": {"VERIFYING", "ROLLING_BACK", "FAILED"},
    "VERIFYING": {"COMMITTING", "ROLLING_BACK", "FAILED"},
    "COMMITTING": {"INSTALLED", "ROLLING_BACK", "FAILED"},
    "ROLLING_BACK": {"ROLLED_BACK", "FAILED"},
}


@dataclass(frozen=True)
class InstallLimits:
    max_files: int = 10_000
    max_file_bytes: int = 128 * 1024 * 1024
    max_total_bytes: int = 2 * 1024 * 1024 * 1024
    chunk_bytes: int = 1024 * 1024


class Transaction:
    def __init__(self):
        now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        self.id = "uaw-txn:" + uuid4().hex
        self.state = "CREATED"
        self.history = [{"state": self.state, "at": now}]

    def transition(self, target):
        if target not in STATES or target not in TRANSITIONS.get(self.state, set()):
            raise ValueError(f"invalid transaction transition: {self.state} -> {target}")
        self.state = target
        self.history.append({"state": target, "at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")})
