"""Read-only inventory ownership and file-integrity verification."""
from __future__ import annotations

import os
import stat
from pathlib import Path, PurePosixPath

from registry.integrity import IntegrityError

from ..destination_validator import _check_existing_components, is_reparse_point
from ..exceptions import DestinationValidationError
from ..filesystem import hash_file, safe_relative
from .models import ownership_manifest


def _untracked_files(root, expected):
    found = []
    for directory, dirs, names in os.walk(root, topdown=True, followlinks=False):
        base = Path(directory)
        for name in list(dirs):
            path = base / name
            if is_reparse_point(path): found.append({"path": path.relative_to(root).as_posix(), "kind": "LINK_OR_JUNCTION"}); dirs.remove(name)
        for name in names:
            path = base / name
            relative = path.relative_to(root).as_posix()
            if is_reparse_point(path): found.append({"path": relative, "kind": "LINK"})
            elif relative not in expected: found.append({"path": relative, "kind": "UNTRACKED_FILE"})
    return sorted(found, key=lambda item: item["path"])


def verify_installation(repository, installation_id, *, persist=True):
    installation = repository.get_installation(installation_id)
    if installation is None: return {"installation_id": installation_id, "status": "UNVERIFIABLE", "error": "installation record was not found", "files": [], "untracked_files": [], "eligible_for_removal": []}
    if installation["installation_status"] == "UNINSTALLED":
        destination = Path(installation["destination_path"])
        try: untracked = _untracked_files(destination, {item["relative_path"] for item in installation.get("files", []) if item.get("file_status") != "REMOVED"}) if destination.is_dir() else []
        except OSError: untracked = []
        return {"installation_id": installation_id, "component_id": installation["component_id"], "component_name": installation["component_name"], "installation": installation, "installation_status": "UNINSTALLED", "destination": str(destination), "status": "UNINSTALLED", "files": [], "untracked_files": untracked, "eligible_for_removal": [], "counts": {"tracked": len(installation.get("files", [])), "verified": 0, "modified": 0, "missing": 0, "unverifiable": 0, "untracked": len(untracked), "shared": 0, "eligible_for_removal": 0}, "error": None}
    issues = []
    destination_text = installation.get("destination_path")
    try:
        destination = Path(destination_text)
        if not destination.is_absolute() or any(part == ".." for part in destination.parts): raise IntegrityError("recorded destination is not a safe absolute path")
        _check_existing_components(destination)
        if destination.exists() and not destination.is_dir(): raise IntegrityError("recorded destination is not a directory")
        files = installation.get("files", [])
        if not files: raise IntegrityError("installation ownership manifest contains no files")
        calculated = ownership_manifest(installation, files)
        if calculated != installation.get("manifest_hash"): raise IntegrityError("ownership manifest hash is inconsistent")
        expected = set()
        normalized_files = []
        for item in files:
            relative = safe_relative(item.get("relative_path", "")).as_posix()
            if relative != item.get("relative_path"): raise IntegrityError("stored relative path is not canonical")
            expected.add(relative)
            absolute = Path(item.get("absolute_path", ""))
            if not absolute.is_absolute() or os.path.normcase(os.path.abspath(absolute)) != os.path.normcase(os.path.abspath(destination.joinpath(*PurePosixPath(relative).parts))):
                raise IntegrityError("stored absolute file path does not match its installation destination")
            if item.get("file_size", -1) < 0 or not isinstance(item.get("sha256"), str) or len(item["sha256"]) != 64:
                raise IntegrityError("stored file ownership data is malformed")
            normalized_files.append((item, destination.joinpath(*PurePosixPath(relative).parts)))
    except (OSError, RuntimeError, ValueError, TypeError, IntegrityError, DestinationValidationError) as exc:
        return {"installation_id": installation_id, "status": "CONFLICTED", "error": str(exc), "files": [], "untracked_files": [], "eligible_for_removal": [], "installation": installation}
    reports = []; eligible = []; status_updates = {}
    present = modified = missing = unverifiable = 0
    for item, path in normalized_files:
        file_id = item["file_id"]; relative = item["relative_path"]
        try:
            _check_existing_components(path)
            if not path.exists():
                file_state = "REMOVED" if item.get("file_status") == "REMOVED" else "MISSING"
            else:
                info = path.lstat()
                if is_reparse_point(path, info) or not stat.S_ISREG(info.st_mode):
                    file_state = "UNVERIFIABLE"
                else:
                    size, digest = hash_file(path)
                    if size == item["file_size"] and digest == item["sha256"]:
                        file_state = "HEALTHY"; present += 1
                        owners = repository.shared_file_owners(installation_id, str(path))
                        if owners: file_state = "CONFLICTED"
                        else: eligible.append({"file_id": file_id, "relative_path": relative, "absolute_path": str(path), "file_size": size, "sha256": digest})
                    else:
                        file_state = "MODIFIED"; modified += 1; present += 1
        except (OSError, RuntimeError, ValueError, DestinationValidationError) as exc:
            file_state = "UNVERIFIABLE"; issues.append(f"{relative}: {exc}")
        if file_state == "MISSING": missing += 1
        if file_state == "UNVERIFIABLE": unverifiable += 1
        if file_state == "CONFLICTED": issues.append(f"{relative}: another active installation claims this path")
        status_updates[file_id] = file_state
        reports.append({"file_id": file_id, "relative_path": relative, "absolute_path": str(path), "status": file_state, "expected_size": item["file_size"], "expected_sha256": item["sha256"]})
    try:
        untracked = _untracked_files(destination, expected) if destination.is_dir() else []
    except OSError as exc:
        untracked = []; issues.append(f"cannot enumerate destination: {exc}"); unverifiable += 1
    if issues: status = "CONFLICTED"
    elif unverifiable: status = "UNVERIFIABLE"
    elif missing and present: status = "PARTIAL"
    elif missing: status = "MISSING"
    elif modified: status = "MODIFIED"
    elif untracked: status = "UNTRACKED"
    else: status = "HEALTHY"
    if persist: repository.update_file_statuses(installation_id, status_updates)
    return {"installation_id": installation_id, "component_id": installation["component_id"], "component_name": installation["component_name"], "installation_status": installation["installation_status"], "destination": str(destination), "status": status, "files": reports, "untracked_files": untracked, "eligible_for_removal": eligible, "counts": {"tracked": len(reports), "verified": sum(item["status"] == "HEALTHY" for item in reports), "modified": modified, "missing": missing, "unverifiable": unverifiable, "untracked": len(untracked), "shared": sum(item["status"] == "CONFLICTED" for item in reports), "eligible_for_removal": len(eligible)}, "warnings": issues, "error": None}


def verify_all(repository):
    return [verify_installation(repository, row["installation_id"]) for row in repository.list_installations()]
