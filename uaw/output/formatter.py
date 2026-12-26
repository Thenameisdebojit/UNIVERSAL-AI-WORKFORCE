from __future__ import annotations

import json


def render(value, as_json=False):
    if as_json:
        return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    if isinstance(value, dict):
        lines = []
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                lines.append(f"{key.replace('_', ' ').title()}:\n{json.dumps(item, ensure_ascii=False, indent=2)}")
            else:
                lines.append(f"{key.replace('_', ' ').title()}: {item}")
        return "\n".join(lines)
    if isinstance(value, list):
        return "\n".join(f"{i + 1}. {row.get('component', row).get('name', row.get('component', row).get('id', row)) if isinstance(row, dict) else row}" for i, row in enumerate(value)) or "No results."
    return str(value)
