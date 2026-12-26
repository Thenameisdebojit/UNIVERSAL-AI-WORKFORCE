"""Safe update detection, planning, backups, execution, rollback and recovery."""
from .detector import detect_updates
from .planner import build_update_plan
from .engine import UpdateEngine
from .rollback import RollbackEngine
from .coordinator import MultiUpdateCoordinator

__all__ = ["detect_updates", "build_update_plan", "UpdateEngine", "RollbackEngine", "MultiUpdateCoordinator"]
