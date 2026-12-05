import base64
import hashlib
import hmac
import secrets

from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
import jwt

from cryptography.fernet import Fernet

from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    UserNotFoundErrorMB,
    InactiveUserErrorMB,
    ExternalAuthConfigurationErrorMB,
    ExternalAuthStateErrorMB,
    ExternalAuthTokenErrorMB,
    ExternalAccountLinkRequiredErrorMB,
    ExternalAccountNotFoundErrorMB,
    ExternalAccountUnlinkErrorMB,
)

from app_resource.repositories.user_repository import (
    UserRepositoryMB,
)

from app_resource.repositories.external_account_repository import (
    ExternalAccountRepositoryMB,
)

from app_resource.repositories.oauth_login_attempt_repository import (
    OAuthLoginAttemptRepositoryMB,
)

from app_resource.services.auth_service import AuthServiceMB


class ExternalAuthServiceMB:

    PROVIDER = "google"

    def __init__(self, db: Session):

        self.db = db

        self.user_repository = UserRepositoryMB(db)

        self.external_repository = ExternalAccountRepositoryMB(db)

        self.attempt_repository = OAuthLoginAttemptRepositoryMB(db)

        self.auth_service = AuthServiceMB(db)

    def validate_google_configurationMB(self):

        if not all([
            settings.GOOGLE_CLIENT_ID,
            settings.GOOGLE_CLIENT_SECRET,
            settings.GOOGLE_REDIRECT_URI,
            settings.GOOGLE_OAUTH_ENCRYPTION_KEY,
        ]):

            raise ExternalAuthConfigurationErrorMB(
                "Google authentication is not configured"
            )

    def get_encryption_serviceMB(self):

        self.validate_google_configurationMB()

        key = (
            settings.GOOGLE_OAUTH_ENCRYPTION_KEY
            .get_secret_value()
        )

        return Fernet(key.encode("utf-8"))

    def hash_valueMB(self, value: str):

        return hashlib.sha256(
            value.encode("utf-8")
        ).hexdigest()

    def encrypt_code_verifierMB(self, verifier: str):

        encrypted = self.get_encryption_serviceMB().encrypt(
            verifier.encode("utf-8")
        )

        return encrypted.decode("utf-8")

    def decrypt_code_verifierMB(self, encrypted: str):

        try:

            decrypted = self.get_encryption_serviceMB().decrypt(
                encrypted.encode("utf-8")
            )

            return decrypted.decode("utf-8")

        except Exception as exc:

            raise ExternalAuthStateErrorMB(
                "Unable to validate OAuth attempt"
            ) from exc

    def generate_pkce_challengeMB(self, verifier: str):

        digest = hashlib.sha256(
            verifier.encode("utf-8")
        ).digest()

        return base64.urlsafe_b64encode(
            digest
        ).rstrip(b"=").decode("utf-8")

    def create_google_authorization_urlMB(
        self,
        link_user_id: int | None = None,
    ):

        self.validate_google_configurationMB()

        state = secrets.token_urlsafe(32)

        nonce = secrets.token_urlsafe(32)

        code_verifier = secrets.token_urlsafe(64)

        code_challenge = self.generate_pkce_challengeMB(
            code_verifier
        )

        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=settings.GOOGLE_STATE_EXPIRE_MINUTES
        )

        try:

            self.attempt_repository.create_login_attemptMB(
                state_hash=self.hash_valueMB(state),
                nonce_hash=self.hash_valueMB(nonce),
                code_verifier_encrypted=(
                    self.encrypt_code_verifierMB(code_verifier)
                ),
                expires_at=expires_at,
                link_user_id=link_user_id,
            )

            self.db.commit()

        except Exception:

            self.db.rollback()
            raise

        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "nonce": nonce,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        }

        return (
            settings.GOOGLE_AUTHORIZATION_URL
            + "?"
            + urlencode(params)
        )

    def consume_google_login_attemptMB(
        self,
        state: str,
    ):

        state_hash = self.hash_valueMB(state)

        try:

            attempt = self.attempt_repository.get_login_attemptMB(
                state_hash
            )

            if not attempt:

                raise ExternalAuthStateErrorMB(
                    "Invalid OAuth state"
                )

            if attempt.used_at is not None:

                raise ExternalAuthStateErrorMB(
                    "OAuth state already used"
                )

            now = datetime.now(timezone.utc)

            if attempt.expires_at <= now:

                raise ExternalAuthStateErrorMB(
                    "OAuth state expired"
                )

            self.attempt_repository.mark_login_attempt_as_usedMB(
                attempt
            )

            self.db.commit()

            code_verifier = self.decrypt_code_verifierMB(
                attempt.code_verifier_encrypted
            )

            return {
                "nonce_hash": attempt.nonce_hash,
                "code_verifier": code_verifier,
                "link_user_id": attempt.link_user_id,
            }

        except ExternalAuthStateErrorMB:

            self.db.rollback()
            raise

        except Exception:

            self.db.rollback()
            raise

    def exchange_google_authorization_codeMB(
        self,
        authorization_code: str,
        code_verifier: str,
    ):

        self.validate_google_configurationMB()

        try:

            with httpx.Client(timeout=15) as client:

                response = client.post(
                    settings.GOOGLE_TOKEN_URL,
                    data={
                        "code": authorization_code,
                        "client_id": settings.GOOGLE_CLIENT_ID,
                        "client_secret": (
                            settings.GOOGLE_CLIENT_SECRET
                            .get_secret_value()
                        ),
                        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                        "grant_type": "authorization_code",
                        "code_verifier": code_verifier,
                    },
                )

                response.raise_for_status()

                token_data = response.json()

            if not token_data.get("id_token"):

                raise ExternalAuthTokenErrorMB(
                    "Google ID token is missing"
                )

            if not token_data.get("access_token"):

                raise ExternalAuthTokenErrorMB(
                    "Google access token is missing"
                )

            return token_data

        except ExternalAuthTokenErrorMB:

            raise

        except Exception as exc:

            raise ExternalAuthTokenErrorMB(
                "Google authorization code exchange failed"
            ) from exc

    def verify_google_identity_tokenMB(
        self,
        identity_token: str,
        expected_nonce_hash: str,
    ):

        try:

            header = jwt.get_unverified_header(
                identity_token
            )

            key_id = header.get("kid")

            if not key_id:

                raise ExternalAuthTokenErrorMB(
                    "Google signing key identifier is missing"
                )

            with httpx.Client(timeout=15) as client:

                response = client.get(
                    settings.GOOGLE_JWKS_URL
                )

                response.raise_for_status()

                jwks = response.json()

            signing_key_data = next(
                (
                    key for key in jwks.get("keys", [])
                    if key.get("kid") == key_id
                ),
                None,
            )

            if not signing_key_data:

                raise ExternalAuthTokenErrorMB(
                    "Google signing key was not found"
                )

            signing_key = jwt.PyJWK.from_dict(
                signing_key_data
            ).key

            claims = jwt.decode(
                identity_token,
                signing_key,
                algorithms=["RS256"],
                audience=settings.GOOGLE_CLIENT_ID,
                issuer=[
                    "https://accounts.google.com",
                    "accounts.google.com",
                ],
                options={
                    "require": [
                        "exp",
                        "iat",
                        "iss",
                        "sub",
                        "aud",
                        "nonce",
                    ]
                },
            )

            received_nonce = claims.get("nonce")

            if not isinstance(received_nonce, str):

                raise ExternalAuthTokenErrorMB(
                    "Invalid Google nonce"
                )

            if not hmac.compare_digest(
                self.hash_valueMB(received_nonce),
                expected_nonce_hash,
            ):

                raise ExternalAuthTokenErrorMB(
                    "Google nonce mismatch"
                )

            return claims

        except ExternalAuthTokenErrorMB:

            raise

        except Exception as exc:

            raise ExternalAuthTokenErrorMB(
                "Google identity token verification failed"
            ) from exc

    def get_google_user_informationMB(
        self,
        access_token: str,
        identity_claims: dict,
    ):

        try:

            with httpx.Client(timeout=15) as client:

                response = client.get(
                    settings.GOOGLE_USERINFO_URL,
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                )

                response.raise_for_status()

                user_information = response.json()

            if user_information.get("sub") != identity_claims.get("sub"):

                raise ExternalAuthTokenErrorMB(
                    "Google user identity mismatch"
                )

            if not user_information.get("email"):

                raise ExternalAuthTokenErrorMB(
                    "Google email is missing"
                )

            email_verified = user_information.get(
                "email_verified",
                False,
            )

            if email_verified not in (True, "true"):

                raise ExternalAuthTokenErrorMB(
                    "Google email is not verified"
                )

            return user_information

        except ExternalAuthTokenErrorMB:

            raise

        except Exception as exc:

            raise ExternalAuthTokenErrorMB(
                "Unable to retrieve Google user information"
            ) from exc

    def find_or_create_user_from_googleMB(
        self,
        user_information: dict,
        link_user_id: int | None = None,
    ):

        provider_user_id = user_information["sub"]

        email = user_information["email"]

        external_account = (
            self.external_repository.get_external_accountMB(
                self.PROVIDER,
                provider_user_id,
            )
        )

        if external_account:

            user = self.user_repository.get_user_by_idMB(
                external_account.user_id
            )

            if not user:

                raise UserNotFoundErrorMB(
                    "Linked local user was not found"
                )

            if link_user_id is not None:

                if user.id != link_user_id:

                    raise ExternalAuthStateErrorMB(
                        "Google account belongs to another user"
                    )

            return user

        if link_user_id is not None:

            user = self.user_repository.get_user_by_idMB(
                link_user_id
            )

            if not user:

                raise UserNotFoundErrorMB(
                    "Local user was not found"
                )

            if not user.is_active:

                raise InactiveUserErrorMB(
                    "Account is inactive"
                )

        else:

            existing_user = self.user_repository.get_user_by_emailMB(
                email
            )

            if existing_user:

                raise ExternalAccountLinkRequiredErrorMB(
                    "Sign in using your existing account before linking Google"
                )

            email_username = email.split("@")[0][:40]

            username = email_username

            while self.user_repository.get_user_by_usernameMB(username):

                username = (
                    email_username
                    + "_"
                    + secrets.token_hex(4)
                )

            full_name = user_information.get("name", "").strip()

            name_parts = full_name.split(maxsplit=1)

            first_name = (
                user_information.get("given_name")
                or (name_parts[0] if name_parts else "Google")
            )

            last_name = (
                user_information.get("family_name")
                or (name_parts[1] if len(name_parts) > 1 else "User")
            )

            user = self.user_repository.create_userMB({
                "username": username,
                "email": email,
                "hashed_password": None,
                "first_name": first_name,
                "last_name": last_name,
                "is_active": True,
                "is_verified": True,
            })

        try:

            self.external_repository.create_external_accountMB(
                user_id=user.id,
                provider=self.PROVIDER,
                provider_user_id=provider_user_id,
                provider_email=email,
            )

            self.db.commit()
            self.db.refresh(user)

            return user

        except Exception:

            self.db.rollback()
            raise

    def login_with_googleMB(
        self,
        authorization_code: str,
        state: str,
        device_name: str | None = None,
        ip_address: str | None = None,
    ):

        attempt = self.consume_google_login_attemptMB(
            state
        )

        token_data = self.exchange_google_authorization_codeMB(
            authorization_code,
            attempt["code_verifier"],
        )

        identity_claims = self.verify_google_identity_tokenMB(
            token_data["id_token"],
            attempt["nonce_hash"],
        )

        user_information = self.get_google_user_informationMB(
            token_data["access_token"],
            identity_claims,
        )

        user = self.find_or_create_user_from_googleMB(
            user_information,
            attempt["link_user_id"],
        )

        if attempt["link_user_id"] is not None:

            return {
                "message": "Google account linked successfully",
                "linked": True,
            }

        tokens = self.auth_service.create_authenticated_sessionMB(
            user,
            device_name=device_name,
            ip_address=ip_address,
        )

        return {
            "message": "Google login successful",
            "linked": False,
            **tokens,
        }

    def link_google_account_to_userMB(
        self,
        user_id: int,
    ):

        return self.create_google_authorization_urlMB(
            link_user_id=user_id
        )

    def unlink_external_accountMB(
        self,
        user_id: int,
        account_id: int,
    ):

        account = self.external_repository.get_external_account_by_idMB(
            account_id
        )

        if not account or account.user_id != user_id:

            raise ExternalAccountNotFoundErrorMB(
                "External account not found"
            )

        user = self.user_repository.get_user_by_idMB(
            user_id
        )

        if not user:

            raise UserNotFoundErrorMB(
                "User not found"
            )

        external_count = (
            self.external_repository.count_user_external_accountsMB(
                user_id
            )
        )

        if not user.hashed_password and external_count <= 1:

            raise ExternalAccountUnlinkErrorMB(
                "Cannot unlink the only available login method"
            )

        try:

            self.external_repository.delete_external_accountMB(
                account
            )

            self.db.commit()

            return {
                "message": "External account unlinked successfully"
            }

        except Exception:

            self.db.rollback()
            raise