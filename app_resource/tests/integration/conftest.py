
import pytest

from app_resource.services.email_service import EmailServiceMB


@pytest.fixture(autouse=True)
def disable_real_email_delivery_integrationMB(
    monkeypatch,
):

    def mock_send_emailMB(
        self,
        *args,
        **kwargs,
    ):

        return True

    monkeypatch.setattr(
        EmailServiceMB,
        "send_emailMB",
        mock_send_emailMB,
    )
