from pydantic import BaseModel, EmailStr, Field

class PasswordResetRequestSchemaMB(BaseModel):

    email: EmailStr


class PasswordResetConfirmSchemaMB(BaseModel):

    token: str = Field(
        min_length=32,
        max_length=512
    )

    new_password: str = Field(
        min_length=8,
        max_length=128
    )


class PasswordChangeSchemaMB(BaseModel):

    current_password: str = Field(
        min_length=1,
        max_length=128
    )

    new_password: str = Field(
        min_length=8,
        max_length=128
    )


class PasswordResetResponseSchemaMB(BaseModel):

    message: str
