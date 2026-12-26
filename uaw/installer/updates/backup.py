"""Independent plaintext or AES-GCM authenticated backups; no key is stored beside data."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import stat
from pathlib import Path, PurePosixPath
from uuid import uuid4

from uaw.config import load_config

from ..destination_validator import _check_existing_components, is_reparse_point
from ..filesystem import copy_verified, hash_file, safe_relative
from ..models import InstallLimits


def _read_verified(path, size, digest):
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size != size: raise ValueError("file changed type or size while opening")
        with os.fdopen(descriptor, "rb", closefd=False) as stream: data = stream.read()
    finally: os.close(descriptor)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest: raise ValueError("file bytes differ from verified manifest")
    return data


def _write_exclusive(path, data):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    descriptor = os.open(path, flags, 0o600)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())


class BackupManager:
    def __init__(self, repository, *, encrypt=None, passphrase=None):
        self.repository = repository
        self.encrypt = load_config()["encrypt_backups"] if encrypt is None else bool(encrypt)
        self.passphrase = passphrase if passphrase is not None else os.environ.get("UAW_BACKUP_PASSPHRASE")

    def _cipher(self, salt):
        if not self.passphrase: raise ValueError("encrypted backup requires UAW_BACKUP_PASSPHRASE; the passphrase is never stored")
        try: from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        except ImportError as exc: raise ValueError("encrypted backups require the optional cryptography package; install universal-ai-workforce[backup-crypto]") from exc
        key = hashlib.scrypt(self.passphrase.encode("utf-8"), salt=salt, n=32768, r=8, p=1, dklen=32)
        return AESGCM(key)

    def create(self, lifecycle_id, installation):
        backup_id = "uaw-backup:" + uuid4().hex
        root = self.repository.database.path.parent / "backups" / backup_id.replace(":", "_")
        salt = secrets.token_bytes(16) if self.encrypt else None
        cipher = self._cipher(salt) if self.encrypt else None
        _check_existing_components(root)
        root.parent.mkdir(parents=True, exist_ok=True)
        _check_existing_components(root.parent)
        root.mkdir()
        copied = []
        try:
            for item in installation["files"]:
                relative = safe_relative(item["relative_path"]).as_posix()
                source = Path(item["absolute_path"])
                _check_existing_components(source)
                info = source.lstat()
                if is_reparse_point(source, info) or not stat.S_ISREG(info.st_mode): raise ValueError(f"backup source is not a regular file: {relative}")
                plaintext = _read_verified(source, item["file_size"], item["sha256"]) if self.encrypt else None
                destination = root.joinpath(*PurePosixPath(relative).parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                _check_existing_components(destination.parent)
                encryption = None
                if self.encrypt:
                    nonce = secrets.token_bytes(12)
                    aad = json.dumps([backup_id, relative, item["file_size"], item["sha256"]], separators=(",", ":")).encode("utf-8")
                    _write_exclusive(destination, cipher.encrypt(nonce, plaintext, aad))
                    encryption = {"nonce": base64.b64encode(nonce).decode("ascii")}
                else:
                    copy_verified(source, destination, {"size": item["file_size"], "sha256": item["sha256"]}, limits=InstallLimits())
                stored_size, stored_hash = hash_file(destination)
                copied.append({"relative_path": relative, "backup_path": str(destination), "file_size": item["file_size"], "sha256": item["sha256"], "stored_size": stored_size, "stored_sha256": stored_hash, "encryption": encryption})
            encryption_info = {"enabled": self.encrypt, "algorithm": "AES-256-GCM" if self.encrypt else None, "kdf": "scrypt" if self.encrypt else None, "salt": base64.b64encode(salt).decode("ascii") if salt else None, "n": 32768 if salt else None, "r": 8 if salt else None, "p": 1 if salt else None}
            manifest = {"backup_id": backup_id, "installation": {key: value for key, value in installation.items() if key != "files"}, "files": [{key: item[key] for key in ("relative_path", "file_size", "sha256", "stored_size", "stored_sha256", "encryption")} for item in copied], "original_manifest_hash": installation["manifest_hash"], "backup_path": str(root), "lifecycle_id": lifecycle_id, "encryption": encryption_info}
            manifest_hash = hashlib.sha256(json.dumps(manifest, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()
            self.repository.create_backup_record(backup_id, lifecycle_id, installation["installation_id"], root, manifest, manifest_hash, copied)
            return self.repository.backup(backup_id)
        except Exception:
            # Partial backup content is deliberately preserved for diagnosis.
            raise

    def verify(self, backup):
        if not backup or not backup.get("verified"): return {"valid": False, "reason": "backup is not recorded as verified"}
        try:
            root = Path(backup["backup_path"]); _check_existing_components(root)
            if not root.is_dir(): raise ValueError("backup directory is missing")
            manifest = json.loads(backup["manifest_json"])
            digest = hashlib.sha256(json.dumps(manifest, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()
            if digest != backup["manifest_hash"] or manifest.get("backup_id") != backup["backup_id"]: raise ValueError("backup manifest identity or digest is inconsistent")
            encrypted = bool(manifest.get("encryption", {}).get("enabled"))
            cipher = None
            if encrypted:
                salt = base64.b64decode(manifest["encryption"]["salt"], validate=True)
                cipher = self._cipher(salt)
            manifest_files = {item["relative_path"]: item for item in manifest.get("files", [])}
            expected = set()
            for item in backup["files"]:
                relative = safe_relative(item["relative_path"]).as_posix(); expected.add(relative)
                target = root.joinpath(*PurePosixPath(relative).parts)
                if Path(item["backup_path"]) != target: raise ValueError(f"backup path does not match relative path: {relative}")
                _check_existing_components(target)
                info = target.lstat()
                if is_reparse_point(target, info) or not stat.S_ISREG(info.st_mode): raise ValueError(f"backup target is not regular: {relative}")
                metadata = manifest_files.get(relative)
                if not metadata or metadata.get("file_size") != item["file_size"] or metadata.get("sha256") != item["sha256"]: raise ValueError(f"backup metadata mismatch: {relative}")
                stored_size, stored_hash = hash_file(target)
                if stored_size != metadata.get("stored_size") or stored_hash != metadata.get("stored_sha256"): raise ValueError(f"stored backup integrity mismatch: {relative}")
                if encrypted:
                    nonce = base64.b64decode(metadata["encryption"]["nonce"], validate=True)
                    aad = json.dumps([backup["backup_id"], relative, item["file_size"], item["sha256"]], separators=(",", ":")).encode("utf-8")
                    plain = cipher.decrypt(nonce, _read_verified(target, stored_size, stored_hash), aad)
                    if len(plain) != item["file_size"] or hashlib.sha256(plain).hexdigest() != item["sha256"]: raise ValueError(f"decrypted backup integrity mismatch: {relative}")
                elif stored_size != item["file_size"] or stored_hash != item["sha256"]: raise ValueError(f"backup file integrity mismatch: {relative}")
            actual = set()
            for directory, dirs, names in os.walk(root, followlinks=False):
                base = Path(directory)
                for name in list(dirs):
                    path = base / name
                    if is_reparse_point(path): raise ValueError(f"link in backup tree: {path}")
                for name in names: actual.add((base / name).relative_to(root).as_posix())
            if actual != expected: raise ValueError("backup contains missing or untracked files")
            return {"valid": True, "backup_id": backup["backup_id"], "files_verified": len(expected), "encrypted": encrypted, "manifest": manifest}
        except Exception as exc:
            return {"valid": False, "backup_id": backup.get("backup_id") if backup else None, "reason": str(exc)}

    def restore_file(self, backup, item, destination, *, verified=None):
        checked = verified or self.verify(backup)
        if not checked.get("valid"): raise ValueError("backup is not usable: " + checked.get("reason", "unknown error"))
        manifest = checked["manifest"]
        metadata = next((value for value in manifest["files"] if value["relative_path"] == item["relative_path"]), None)
        if not metadata: raise ValueError("backup file is absent from manifest")
        source = Path(item["backup_path"]); target = Path(destination)
        if manifest.get("encryption", {}).get("enabled"):
            cipher = self._cipher(base64.b64decode(manifest["encryption"]["salt"], validate=True))
            nonce = base64.b64decode(metadata["encryption"]["nonce"], validate=True)
            aad = json.dumps([backup["backup_id"], item["relative_path"], item["file_size"], item["sha256"]], separators=(",", ":")).encode("utf-8")
            stored = _read_verified(source, metadata["stored_size"], metadata["stored_sha256"])
            plaintext = cipher.decrypt(nonce, stored, aad)
            if len(plaintext) != item["file_size"] or hashlib.sha256(plaintext).hexdigest() != item["sha256"]: raise ValueError("decrypted restore content failed integrity check")
            _write_exclusive(target, plaintext)
        else:
            copy_verified(source, target, {"size": item["file_size"], "sha256": item["sha256"]}, limits=InstallLimits())
