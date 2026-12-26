"""Versioned, validated UAW configuration with explicit precedence."""
from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path

CONFIG_VERSION = 1
DEFAULTS = {"config_version": CONFIG_VERSION, "root": None, "database_path": None, "log_level": "WARNING", "log_file": None, "structured_logging": False, "color": True, "non_interactive": False, "encrypt_backups": False}
ENV = {"root": "UAW_ROOT", "database_path": "UAW_DATABASE_PATH", "log_level": "UAW_LOG_LEVEL", "log_file": "UAW_LOG_FILE", "structured_logging": "UAW_STRUCTURED_LOGGING", "color": "UAW_COLOR", "non_interactive": "UAW_NON_INTERACTIVE", "encrypt_backups": "UAW_ENCRYPT_BACKUPS"}
KNOWN_KEYS = frozenset(DEFAULTS)
SECRET_KEY = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|credential|private[_-]?key)")


class ConfigurationError(ValueError): pass


def config_directory():
    if os.environ.get("UAW_CONFIG_DIR"): return Path(os.environ["UAW_CONFIG_DIR"]).expanduser()
    if os.name == "nt": return Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming")) / "UniversalAIWorkforce"
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config")) / "uaw"


def config_path(): return config_directory() / "config.json"


def _bool(value, key):
    if isinstance(value, bool): return value
    if isinstance(value, str) and value.casefold() in {"1", "true", "yes", "on"}: return True
    if isinstance(value, str) and value.casefold() in {"0", "false", "no", "off"}: return False
    raise ConfigurationError(f"{key} must be true or false")


def validate_config(data):
    if not isinstance(data, dict): raise ConfigurationError("configuration root must be a JSON object")
    errors = []
    if data.get("config_version") != CONFIG_VERSION: errors.append(f"config_version must be {CONFIG_VERSION}")
    unknown = sorted(set(data) - KNOWN_KEYS)
    if unknown: errors.append("unknown configuration key(s): " + ", ".join(unknown) + "; remove or migrate them explicitly")
    for key in ("root", "database_path", "log_file"):
        value = data.get(key)
        if value is not None and (not isinstance(value, str) or not value.strip()): errors.append(f"{key} must be a non-empty path string or null")
    level = data.get("log_level")
    if level not in {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"}: errors.append("log_level must be CRITICAL, ERROR, WARNING, INFO, or DEBUG")
    for key in ("structured_logging", "color", "non_interactive", "encrypt_backups"):
        if not isinstance(data.get(key), bool): errors.append(f"{key} must be a boolean")
    secret_keys = sorted(key for key in data if SECRET_KEY.search(key))
    if secret_keys: errors.append("secret-like configuration keys are not accepted: " + ", ".join(secret_keys))
    return {"valid": not errors, "errors": errors, "config_version": data.get("config_version"), "unknown_keys": unknown}


def load_config(*, cli=None):
    result = dict(DEFAULTS)
    path = config_path()
    if path.exists():
        try: loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc: raise ConfigurationError(f"cannot read configuration {path}: {exc}") from exc
        if not isinstance(loaded, dict): raise ConfigurationError(f"configuration {path} must contain a JSON object")
        result.update(loaded)
    for key, env_name in ENV.items():
        value = os.environ.get(env_name)
        if value is None: continue
        result[key] = _bool(value, key) if key in {"structured_logging", "color", "non_interactive", "encrypt_backups"} else value
    for key, value in (cli or {}).items():
        if value is not None: result[key] = value
    status = validate_config(result)
    if not status["valid"]: raise ConfigurationError("; ".join(status["errors"]))
    return result


def write_config(data):
    checked = validate_config(data)
    if not checked["valid"]: raise ConfigurationError("; ".join(checked["errors"]))
    directory = config_directory()
    directory.mkdir(parents=True, exist_ok=True)
    if directory.is_symlink(): raise ConfigurationError("configuration directory cannot be a symlink")
    path = config_path()
    if path.exists() and path.is_symlink(): raise ConfigurationError("configuration file cannot be a symlink")
    descriptor, temporary = tempfile.mkstemp(prefix=".uaw-config-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(data, stream, indent=2, sort_keys=True)
            stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
        if os.name != "nt": os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        try: os.unlink(temporary)
        except OSError: pass
    return path


def redact(value):
    if isinstance(value, dict): return {key: "<redacted>" if SECRET_KEY.search(str(key)) else redact(item) for key, item in value.items()}
    if isinstance(value, list): return [redact(item) for item in value]
    if isinstance(value, str):
        value = re.sub(r"(?i)(token|password|api[_-]?key|secret)\s*([=:])\s*[^\s,;]+", r"\1\2<redacted>", value)
        value = re.sub(r"(?i)([?&](?:token|access_token|api[_-]?key|secret|password)=)[^&\s]+", r"\1<redacted>", value)
        value = re.sub(r"(?i)(authorization\s*:\s*bearer\s+)[^\s]+", r"\1<redacted>", value)
        return re.sub(r"(?i)(https?://[^:/\s]+:)[^@/\s]+@", r"\1<redacted>@", value)
    return value
