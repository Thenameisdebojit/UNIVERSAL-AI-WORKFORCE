from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _json_value(value: Any):
    if isinstance(value, Enum): return value.value
    if is_dataclass(value): return {key: _json_value(item) for key, item in asdict(value).items()}
    if isinstance(value, dict): return {str(key): _json_value(value[key]) for key in sorted(value, key=str)}
    if isinstance(value, (list, tuple)): return [_json_value(item) for item in value]
    return value


def model_dict(value): return _json_value(value)


def canonical_json(value) -> str:
    return json.dumps(model_dict(value), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def require_text(value, field, *, allow_empty=False):
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ValueError(f"{field} must be {'a string' if allow_empty else 'non-empty text'}")


def require_id(value, field):
    require_text(value, field)
    if len(value) > 200 or any(ord(c) < 32 for c in value): raise ValueError(f"{field} is not a valid identifier")
