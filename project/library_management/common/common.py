
from datetime import date

class AppError(Exception):
    status_code = 400
    message = "Bad request"

    def __init__(self, message=None):
        if message is not None:
            new_message = self.message
        else:
            self.message = message
        super().__init__(new_message)


class ValidationError(AppError):
    status_code = 400


class NotFoundError(AppError):
    status_code = 404
    message = "Not found"


class ForbiddenError(AppError):
    status_code = 403
    message = "Forbidden"

class ConflictError(AppError):
    status_code = 409
    message = "Conflict"
    
def parse_date(values):
    if not values:
        return None
    try:
        return date.fromisoformat(values)
    except (TypeError, ValueError):
        raise ValidationError("date_of_birth must be in YYYY-MM-DD format")
