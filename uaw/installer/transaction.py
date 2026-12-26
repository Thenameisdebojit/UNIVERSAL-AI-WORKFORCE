"""Transaction coordinator with staging, verification, commit, and bounded rollback."""
from __future__ import annotations

import os
import stat
from pathlib import Path

from .destination_validator import _check_existing_components, validate_destination, is_reparse_point
from .exceptions import DestinationValidationError, InstallationConflict, TransactionError
from .filesystem import copy_verified, remove_owned_tree, verify_tree
from .models import Transaction


def _mkdir_safe(path: Path):
    path = Path(os.path.abspath(path)); cursor = Path(path.anchor)
    for part in path.parts[1:]:
        cursor = cursor / part
        try: cursor.mkdir()
        except FileExistsError: pass
        _check_existing_components(cursor)
        if not cursor.is_dir(): raise DestinationValidationError(f"transaction parent is not a directory: {cursor}")


class FileTransaction:
    def __init__(self, transaction: Transaction, limits):
        self.transaction = transaction
        self.limits = limits
        self.stage_roots = {}
        self.stage_paths = {}
        self.promoted = []
        self.backups = []

    def prepare(self, destinations, source_data, conflict_actions, *, progress=None):
        staged = {}
        for ident in sorted(source_data):
            if conflict_actions[ident] == "SKIP": continue
            target = destinations[ident]
            base, final = target["base"], target["path"]
            _mkdir_safe(base)
            staging_parent = base / ".uaw-staging"
            _mkdir_safe(staging_parent)
            stage_root = staging_parent / self.transaction.id.split(":", 1)[1]
            try: stage_root.mkdir()
            except FileExistsError as exc: raise TransactionError("transaction staging identifier already exists") from exc
            self.stage_roots[ident] = stage_root
            stage = stage_root / final.name
            stage.mkdir()
            self.stage_paths[ident] = stage
            root = source_data[ident]["root"]
            for item in source_data[ident]["files"]:
                source = source_data[ident]["source_paths"][item["path"]]
                destination = stage.joinpath(*item["path"].split("/"))
                copy_verified(source, destination, item, limits=self.limits, progress=progress)
            staged[ident] = stage
        return staged

    def commit(self, destinations, conflict_actions, staged_files, source_data):
        for ident in sorted(staged_files):
            target = destinations[ident]; final = target["path"]
            _check_existing_components(final.parent)
            if final.exists():
                info = final.lstat()
                if is_reparse_point(final, info): raise TransactionError(f"destination became a link during the transaction: {final}")
                if not stat.S_ISDIR(info.st_mode): raise InstallationConflict(f"destination is not a directory: {final}")
                if conflict_actions[ident] == "SKIP": continue
                if conflict_actions[ident] != "REPLACE": raise InstallationConflict(f"destination appeared during transaction: {final}")
                backup_root = target["base"] / ".uaw-backups" / self.transaction.id.split(":", 1)[1]
                _mkdir_safe(backup_root.parent)
                try: backup_root.mkdir()
                except FileExistsError as exc: raise TransactionError("transaction backup identifier already exists") from exc
                backup = backup_root / final.name
                if backup.exists(): raise TransactionError("replacement backup destination already exists")
                os.rename(final, backup)
                self.backups.append((ident, backup, final))
            try:
                os.rename(self.stage_paths[ident], final)
                self.promoted.append((ident, final))
            except OSError:
                if self.backups and self.backups[-1][0] == ident:
                    _, backup, original = self.backups[-1]
                    os.rename(backup, original)
                    self.backups.pop()
                raise
            verify_tree(final, source_data[ident]["files"])
        for ident, stage_root in self.stage_roots.items():
            remove_owned_tree(stage_root, destinations[ident]["base"])

    def rollback(self, destinations, conflict_actions, source_data):
        errors = []
        for ident, final in reversed(self.promoted):
            try:
                verify_tree(final, source_data[ident]["files"])
                remove_owned_tree(final, destinations[ident]["base"])
            except Exception as exc: errors.append(f"could not safely remove promoted files for {ident}: {exc}")
        for ident, backup, original in reversed(self.backups):
            try:
                if original.exists(): raise TransactionError(f"cannot restore backup because destination was recreated: {original}")
                _check_existing_components(backup)
                _check_existing_components(original.parent)
                os.rename(backup, original)
            except Exception as exc: errors.append(f"could not restore replacement backup for {ident}: {exc}")
        for ident, stage_root in self.stage_roots.items():
            try: remove_owned_tree(stage_root, destinations[ident]["base"])
            except Exception as exc: errors.append(f"could not safely remove transaction staging for {ident}: {exc}")
        return errors
