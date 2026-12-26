"""Persistent local installation inventory and safe lifecycle operations."""

from .database import InventoryDatabase, default_database_path
from .repository import InstallationRepository

__all__ = ["InventoryDatabase", "InstallationRepository", "default_database_path"]
