"""Small standard-library version/specifier engine for common PEP 440 forms."""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import total_ordering

_VERSION = re.compile(r"^(?:(\d+)!)?(\d+(?:\.\d+)*)(?:[-_.]?(a|alpha|b|beta|c|rc|pre|preview)[-_.]?(\d+))?(?:[-_.]?post[-_.]?(\d+))?(?:[-_.]?dev[-_.]?(\d+))?(?:\+([a-z0-9]+(?:[-_.][a-z0-9]+)*))?$", re.I)


@total_ordering
@dataclass(frozen=True)
class Version:
    raw: str
    epoch: int
    release: tuple[int, ...]
    pre: tuple[int, int] | None
    post: int | None
    dev: int | None
    local: tuple[tuple[int, object], ...] | None

    @classmethod
    def parse(cls, value: str) -> "Version":
        if not isinstance(value, str): raise ValueError("version must be a string")
        match = _VERSION.fullmatch(value.strip())
        if not match: raise ValueError(f"invalid or unsupported version: {value!r}")
        epoch, release, pre, pre_num, post, dev, local = match.groups()
        pre_map = {"a": 0, "alpha": 0, "b": 1, "beta": 1, "c": 2, "rc": 2, "pre": 2, "preview": 2}
        local_key = None
        if local:
            local_key = tuple((0, int(part)) if part.isdigit() else (1, part) for part in re.split(r"[-_.]", local.lower()))
        return cls(value, int(epoch or 0), tuple(int(x) for x in release.split(".")), (pre_map[pre.lower()], int(pre_num or 0)) if pre else None, int(post) if post is not None else None, int(dev) if dev is not None else None, local_key)

    def _key(self):
        release = list(self.release)
        while len(release) > 1 and release[-1] == 0: release.pop()
        if self.pre is not None: pre = (0, *self.pre)
        elif self.dev is not None and self.post is None: pre = (0, -1, 0)
        else: pre = (1, 0, 0)
        post = (0, 0) if self.post is None else (1, self.post)
        dev = (1, 0) if self.dev is None else (0, self.dev)
        local = (0,) if self.local is None else (1, *self.local)
        return self.epoch, tuple(release), pre, post, dev, local

    def __lt__(self, other):
        if not isinstance(other, Version): return NotImplemented
        return self._key() < other._key()

    def __eq__(self, other):
        return isinstance(other, Version) and self._key() == other._key()


def _release_upper(value: Version, compatible=False):
    parts = list(value.release)
    index = max(0, len(parts) - (2 if compatible and len(parts) > 1 else 1))
    parts[index] += 1
    return Version.parse(".".join(map(str, parts[:index + 1])))


def satisfies(version: str, constraint: str | None) -> bool:
    if not constraint or not constraint.strip(): return True
    actual = Version.parse(version)
    for raw in constraint.split(","):
        spec = raw.strip()
        if not spec: raise ValueError("empty version constraint")
        if spec.startswith("^"):
            base = Version.parse(spec[1:]); upper = list(base.release)
            pivot = next((i for i, part in enumerate(upper) if part), len(upper) - 1)
            upper[pivot] += 1
            upper = Version.parse(".".join(map(str, upper[:pivot + 1])))
            okay = base <= actual < upper
        elif spec.startswith("~") and not spec.startswith("~="):
            base = Version.parse(spec[1:]); parts = list(base.release); index = min(1, len(parts) - 1); parts[index] += 1; upper = Version.parse(".".join(map(str, parts[:index + 1])))
            okay = base <= actual < upper
        else:
            op = next((op for op in ("~=", ">=", "<=", "==", "!=", ">", "<", "=") if spec.startswith(op)), "==")
            target = spec[len(op):].strip()
            wildcard = target.endswith(".*") and op in {"==", "!="}
            if wildcard:
                prefix = tuple(int(x) for x in target[:-2].split("."))
                matched = actual.epoch == 0 and actual.release[:len(prefix)] == prefix
                okay = matched if op == "==" else not matched
            else:
                expected = Version.parse(target)
                okay = {"==": actual == expected, "=": actual == expected, "!=": actual != expected, ">=": actual >= expected, "<=": actual <= expected, ">": actual > expected, "<": actual < expected}.get(op, False)
                if op == "~=": okay = expected <= actual < _release_upper(expected, compatible=True)
        if not okay: return False
    return True


def assess_version(value, constraint=None):
    if value is None: return {"status": "unknown", "version": None, "constraint": constraint, "satisfies": None}
    try: Version.parse(value)
    except (ValueError, TypeError) as exc: return {"status": "invalid", "version": value, "constraint": constraint, "satisfies": False, "reason": str(exc)}
    try: okay = satisfies(value, constraint)
    except (ValueError, TypeError) as exc: return {"status": "invalid", "version": value, "constraint": constraint, "satisfies": False, "reason": str(exc)}
    return {"status": "known" if okay else "incompatible", "version": value, "constraint": constraint, "satisfies": okay}
