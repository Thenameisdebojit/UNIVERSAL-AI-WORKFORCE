"""Conflict-policy checks for non-overwriting installation targets."""
from __future__ import annotations

from pathlib import Path

from .exceptions import InstallationConflict

POLICIES = {"fail_if_exists", "skip_existing", "replace_with_authorization"}


def check_conflict(destination, policy):
    if policy not in POLICIES: raise InstallationConflict(f"unsupported conflict policy: {policy}")
    destination = Path(destination)
    if not destination.exists(): return "INSTALL"
    if policy == "fail_if_exists": raise InstallationConflict(f"destination already exists: {destination}")
    if policy == "skip_existing": return "SKIP"
    return "REPLACE"
