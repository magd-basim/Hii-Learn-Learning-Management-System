import json
import logging

from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)

from app_resource.core.config import settings

from app_resource.models.user import UserModelMB

from app_resource.schemas.external_auth import (
    ExternalAccountResponseSchemaMB,
)

from app_resource.services.external_auth_service import (
    ExternalAuthServiceMB,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/auth",
    tags=["External Authentication"],
)


def build_google_callback_htmlMB(
    result: dict,
) -> HTMLResponse:
    frontend_url = urlsplit(settings.FRONTEND_URL)

    if (
        frontend_url.scheme not in ("http", "https")
        or not frontend_url.netloc
    ):
        raise ValueError(
            "FRONTEND_URL must be an absolute HTTP or HTTPS URL"
        )

    frontend_origin = (
        f"{frontend_url.scheme}://{frontend_url.netloc}"
    )

    payload_json = json.dumps(
        result,
        ensure_ascii=True,
        separators=(",", ":"),
    )

    payload_json = (
        payload_json
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )

    frontend_origin_json = json.dumps(
        frontend_origin,
        ensure_ascii=True,
    )

    html_content = f"""
    <!doctype html>
    <html lang="en">
      <head>
        <meta charset="UTF-8" />
        <meta
          name="viewport"
          content="width=device-width, initial-scale=1.0"
        />
        <title>Hii Learn - Google Sign In</title>

        <style>
          * {{
            box-sizing: border-box;
          }}

          body {{
            min-height: 100vh;
            margin: 0;
            display: grid;
            place-items: center;
            padding: 24px;
            color: #f7f5fc;
            background: #0b0a12;
            font-family: Arial, sans-serif;
          }}

          main {{
            width: min(440px, 100%);
            padding: 32px;
            text-align: center;
            background: #151321;
            border: 1px solid #332e43;
            border-radius: 18px;
          }}

          h1 {{
            margin: 0 0 12px;
            font-size: 22px;
          }}

          p {{
            margin: 0;
            color: #c1bbcf;
            line-height: 1.7;
          }}
        </style>
      </head>

      <body>
        <main>
          <h1>Hii Learn</h1>
          <p id="callback-status">
            Completing Google authentication...
          </p>
        </main>

        <script>
          (() => {{
            const payload = {payload_json};
            const targetOrigin = {frontend_origin_json};

            const statusElement = document.getElementById(
              "callback-status"
            );

            const message = {{
              type: "HII_LEARN_GOOGLE_AUTH",
              payload: payload
            }};

            if (window.opener && !window.opener.closed) {{
              window.opener.postMessage(
                message,
                targetOrigin
              );

              statusElement.textContent =
                "Authentication response sent. This window will close.";

              window.setTimeout(() => {{
                window.close();
              }}, 250);

              return;
            }}

            statusElement.textContent = payload.error
              ? payload.message
              : "Return to Hii Learn. You can close this window.";
          }})();
        </script>
      </body>
    </html>
    """

    return HTMLResponse(
        content=html_content,
        headers={
            "Cache-Control": "no-store, max-age=0",
            "Pragma": "no-cache",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": (
                "default-src 'none'; "
                "script-src 'unsafe-inline'; "
                "style-src 'unsafe-inline'; "
                "base-uri 'none'; "
                "frame-ancestors 'none'"
            ),
        },
    )


@router.get("/google/login")
def google_login_endpointMB(
    db: Session = Depends(get_db_sessionMB),
):
    service = ExternalAuthServiceMB(db)

    authorization_url = (
        service.create_google_authorization_urlMB()
    )

    return RedirectResponse(
        url=authorization_url
    )


@router.get("/google/link")
def google_link_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = ExternalAuthServiceMB(db)

    authorization_url = (
        service.link_google_account_to_userMB(
            current_user.id
        )
    )

    return {
        "authorization_url": authorization_url,
    }


@router.get(
    "/google/callback",
    response_class=HTMLResponse,
)
def google_callback_endpointMB(
    code: str,
    state: str,
    request: Request,
    db: Session = Depends(get_db_sessionMB),
):
    service = ExternalAuthServiceMB(db)

    device_name = request.headers.get("user-agent")

    ip_address = (
        request.client.host
        if request.client
        else None
    )

    try:
        result = service.login_with_googleMB(
            authorization_code=code,
            state=state,
            device_name=device_name,
            ip_address=ip_address,
        )

    except Exception:
        logger.exception(
            "Google authentication callback failed"
        )

        result = {
            "message": (
                "Google sign-in could not be completed. "
                "Please return to Hii Learn and try again."
            ),
            "linked": False,
            "error": True,
        }

    return build_google_callback_htmlMB(result)


@router.get(
    "/external-accounts",
    response_model=list[ExternalAccountResponseSchemaMB],
)
def get_external_accounts_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = ExternalAuthServiceMB(db)

    return service.external_repository.get_user_external_accountsMB(
        current_user.id
    )


@router.delete(
    "/external-accounts/{account_id}",
)
def unlink_external_account_endpointMB(
    account_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = ExternalAuthServiceMB(db)

    return service.unlink_external_accountMB(
        user_id=current_user.id,
        account_id=account_id,
    )