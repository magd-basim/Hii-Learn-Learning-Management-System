from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class SettingsMB(BaseSettings):

    APP_NAME: str = "hii_learn"

    APP_ENV: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    DEBUG: bool = True

    DATABASE_URL: str
    TEST_DATABASE_URL: str

    SECRET_KEY: SecretStr
    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 15
    EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES: int = 30
    EMAIL_VERIFICATION_RESEND_WAIT_SECONDS: int = 60

    SMTP_HOST: str
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: SecretStr
    SMTP_FROM_EMAIL: str
    SMTP_USE_TLS: bool = True

    EMAIL_VERIFICATION_URL: str = "http://localhost:5173/verify-email"
    PASSWORD_RESET_URL: str = "http://localhost:5173/reset-password"

    EMAIL_OTP_SECRET: SecretStr

    FRONTEND_URL: str = "http://localhost:5173"

    GOOGLE_CLIENT_ID: str | None = None
    GOOGLE_CLIENT_SECRET: SecretStr | None = None
    GOOGLE_REDIRECT_URI: str | None = None

    GOOGLE_AUTHORIZATION_URL: str = (
        "https://accounts.google.com/o/oauth2/v2/auth"
    )

    GOOGLE_TOKEN_URL: str = (
        "https://oauth2.googleapis.com/token"
    )

    GOOGLE_USERINFO_URL: str = (
        "https://openidconnect.googleapis.com/v1/userinfo"
    )

    GOOGLE_JWKS_URL: str = (
        "https://www.googleapis.com/oauth2/v3/certs"
    )

    GOOGLE_STATE_EXPIRE_MINUTES: int = 10
    GOOGLE_OAUTH_ENCRYPTION_KEY: SecretStr | None = None

    TWO_FACTOR_ENCRYPTION_KEY: SecretStr | None = None
    TWO_FACTOR_CODE_EXPIRE_MINUTES: int = 5
    TWO_FACTOR_LOGIN_CHALLENGE_EXPIRE_MINUTES: int = 5
    TWO_FACTOR_MAX_ATTEMPTS: int = 5
    TWO_FACTOR_RESEND_WAIT_SECONDS: int = 60
    TWO_FACTOR_RECOVERY_CODE_COUNT: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = SettingsMB()  # type: ignore[call-arg]