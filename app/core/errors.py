class AppError(Exception):
    """Base exception for application-owned errors."""


class DuplicateUserError(AppError):
    pass


class InvalidCredentialsError(AppError):
    pass


class AuthenticationError(AppError):
    pass


class DuplicateEventCodeError(AppError):
    pass


class EventNotFoundError(AppError):
    pass
