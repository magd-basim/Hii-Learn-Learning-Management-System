
from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.main import app
from app_resource.models.notification import NotificationModelMB
from app_resource.models.user import UserModelMB
from app_resource.services.notification_service import (
    NotificationServiceMB,
)


def test_notifications_api_workflowMB(
    client,
    db_session,
):

    first_user = UserModelMB(
        username="notificationsapiuser",
        email="notificationsapiuser@example.com",
        hashed_password=None,
        first_name="Notification",
        last_name="API",
        is_active=True,
        is_verified=True,
    )

    second_user = UserModelMB(
        username="notificationsapiother",
        email="notificationsapiother@example.com",
        hashed_password=None,
        first_name="Other",
        last_name="User",
        is_active=True,
        is_verified=True,
    )

    db_session.add_all([
        first_user,
        second_user,
    ])

    db_session.flush()

    service = NotificationServiceMB(db_session)

    notification = service.create_user_notificationMB(
        user_id=first_user.id,
        title="API Test Notification",
        message="This notification belongs to the first user.",
        notification_type="system",
        event_key="notifications-api-test:first-user",
    )

    active_user = {
        "user": first_user,
    }

    previous_override = app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: active_user["user"]

    try:

        list_response = client.get(
            "/api/v1/notifications"
        )

        assert list_response.status_code == 200

        list_data = list_response.json()

        assert list_data["total"] == 1
        assert list_data["items"][0]["id"] == notification.id
        assert list_data["items"][0]["is_read"] is False

        unread_response = client.get(
            "/api/v1/notifications/unread-count"
        )

        assert unread_response.status_code == 200
        assert unread_response.json()["unread_count"] == 1

        read_response = client.post(
            f"/api/v1/notifications/{notification.id}/read"
        )

        assert read_response.status_code == 200
        assert read_response.json()["is_read"] is True

        unread_response = client.get(
            "/api/v1/notifications/unread-count"
        )

        assert unread_response.json()["unread_count"] == 0

        second_notification = service.create_user_notificationMB(
            user_id=first_user.id,
            title="Second Notification",
            message="This notification will be used for read-all.",
            notification_type="system",
            event_key="notifications-api-test:second",
        )

        unread_response = client.get(
            "/api/v1/notifications/unread-count"
        )

        assert unread_response.json()["unread_count"] == 1

        read_all_response = client.post(
            "/api/v1/notifications/read-all"
        )

        assert read_all_response.status_code == 200
        assert read_all_response.json()["updated_count"] == 1

        active_user["user"] = second_user

        forbidden_response = client.post(
            f"/api/v1/notifications/{second_notification.id}/read"
        )

        assert forbidden_response.status_code == 403

        active_user["user"] = first_user

        delete_response = client.delete(
            f"/api/v1/notifications/{second_notification.id}"
        )

        assert delete_response.status_code == 204

        deleted_notification = db_session.get(
            NotificationModelMB,
            second_notification.id,
        )

        assert deleted_notification is None

    finally:

        if previous_override is None:

            app.dependency_overrides.pop(
                get_current_authenticated_userMB,
                None,
            )

        else:

            app.dependency_overrides[
                get_current_authenticated_userMB
            ] = previous_override
