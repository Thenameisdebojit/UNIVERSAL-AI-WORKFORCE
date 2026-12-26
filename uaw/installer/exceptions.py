"""Typed failures from the file-only installation engine."""


class InstallationError(RuntimeError):
    """Base class for a refused or failed installation."""

    def __init__(self, message, *, transaction=None):
        super().__init__(message)
        self.transaction = transaction


class AuthorizationRequired(InstallationError):
    pass


class PlanValidationError(InstallationError):
    pass


class InstallationBlocked(InstallationError):
    pass


class DestinationValidationError(InstallationError):
    pass


class InstallationConflict(InstallationError):
    pass


class TransactionError(InstallationError):
    pass


class TrackingError(InstallationError):
    pass
