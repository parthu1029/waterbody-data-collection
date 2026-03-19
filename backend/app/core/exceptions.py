class DomainError(Exception):
    """Base domain exception."""
    pass


class NotFoundError(DomainError):
    """Entity not found."""
    pass


class ValidationError(DomainError):
    """Invalid user input."""
    pass


class ConflictError(DomainError):
    """Data conflict."""
    pass


class DatabaseError(DomainError):
    """Database failure."""
    pass
