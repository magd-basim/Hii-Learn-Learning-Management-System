
class BusinessErrorMB(Exception):
    pass


class UserAlreadyExistsErrorMB(BusinessErrorMB):
    pass


class UserNotFoundErrorMB(BusinessErrorMB):
    pass


class InactiveUserErrorMB(BusinessErrorMB):
    pass


class InvalidCredentialsErrorMB(BusinessErrorMB):
    pass


class LockedUserAccountErrorMB(BusinessErrorMB):
    pass


class InvalidTokenErrorMB(BusinessErrorMB):
    pass


class ExpiredTokenErrorMB(BusinessErrorMB):
    pass


class RevokedTokenErrorMB(BusinessErrorMB):
    pass
