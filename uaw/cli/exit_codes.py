"""Stable process exit-code contract for UAW commands."""
from enum import IntEnum


class ExitCode(IntEnum):
    SUCCESS = 0
    FAILURE = 1
    ARGUMENT = 2
    CONFIGURATION = 3
    REGISTRY_INTEGRITY = 4
    SECURITY_BLOCKED = 5
    DEPENDENCY_CONFLICT = 6
    FILESYSTEM = 7
    TRANSACTION_RECOVERY = 8
    CANCELLED = 9


def for_exception(exc):
    from uaw.config import ConfigurationError
    from uaw.installer.exceptions import AuthorizationRequired, DestinationValidationError, InstallationBlocked, InstallationConflict, TrackingError, TransactionError
    from uaw.registry.adapter import RegistryError
    if isinstance(exc, ConfigurationError): return ExitCode.CONFIGURATION
    if isinstance(exc, RegistryError): return ExitCode.REGISTRY_INTEGRITY
    if isinstance(exc, (TrackingError, TransactionError)): return ExitCode.TRANSACTION_RECOVERY
    if isinstance(exc, (AuthorizationRequired, InstallationBlocked)): return ExitCode.SECURITY_BLOCKED
    if isinstance(exc, InstallationConflict): return ExitCode.DEPENDENCY_CONFLICT if "dependenc" in str(exc).casefold() else ExitCode.TRANSACTION_RECOVERY
    if isinstance(exc, (DestinationValidationError, OSError, PermissionError)): return ExitCode.FILESYSTEM
    if isinstance(exc, ValueError): return ExitCode.ARGUMENT
    return ExitCode.FAILURE
