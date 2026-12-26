"""Load canonical component files from a built registry."""
from __future__ import annotations

import json
from pathlib import Path


def load_registry(directory: str | Path) -> list[dict]:
    root = Path(directory)
    catalog = json.loads((root / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    rows = []
    for kind in catalog["component_types"]:
        rows.extend(json.loads((root / "catalog" / "components" / f"{kind}.json").read_text(encoding="utf-8")))
    return rows
