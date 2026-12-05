from pydantic import BaseModel, EmailStr, Field

class EmailVerificationRequestSchemaMB(BaseModel):
    email: EmailStr


class EmailVerificationConfirmSchemaMB(BaseModel):

    token: str = Field(
        min_length=32,
        max_length=512
    )


class EmailVerificationResponseSchemaMB(BaseModel):

    message: str
    is_verified: bool


class EmailVerificationResendSchemaMB(BaseModel):
    pass
