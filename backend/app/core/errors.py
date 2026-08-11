class AppError(Exception):
    """Base exception for expected application errors."""


class ConfigurationError(AppError):
    pass


class IndexNotReadyError(AppError):
    pass


class GuardrailRejectedError(AppError):
    pass


class DocumentIngestionError(AppError):
    pass
