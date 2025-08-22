from app.shared.exceptions import ValidationError
class InvalidEmailError(ValidationError):
    pass
class InvalidNameError(ValidationError):
    pass
