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


class BookingNotFoundError(AppError):
    pass


class InsufficientSeatsError(AppError):
    pass


class EventStartedError(AppError):
    pass


class BookingOwnershipError(AppError):
    pass


class BookingAlreadyCancelledError(AppError):
    pass
