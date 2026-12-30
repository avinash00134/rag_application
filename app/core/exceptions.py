class AppError(Exception):
    status, message = 400, "Request failed"
    def __init__(self, message: str | None = None):
        self.message = message or self.message

class AuthError(AppError): status, message = 401, "Invalid credentials"
class Forbidden(AppError): status, message = 403, "Not permitted"
class Conflict(AppError): status, message = 409, "Already exists"
