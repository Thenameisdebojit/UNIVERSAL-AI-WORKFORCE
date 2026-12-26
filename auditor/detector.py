"""Component identification helpers; discovery lives in scanner."""

def classify_path(path: str) -> str | None:
    parts = path.replace("\\", "/").lower().split("/")
    known = {"skills", "agents", "hooks", "commands", "mcps", "plugins", "settings", "mods", "loops"}
    matches = [p for p in parts[:-1] if p in known]
    return matches[-1] if matches else None
