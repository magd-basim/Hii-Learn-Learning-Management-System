
from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.models.user import UserModelMB


def create_ownership_test_userMB(
    db_session,
    username: str,
    email: str,
):

    user = UserModelMB(
        username=username,
        email=email,
        hashed_password="test-password-hash",
        first_name="Ownership",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_user_can_access_own_resourceMB(
    client,
    db_session,
):

    user = create_ownership_test_userMB(
        db_session,
        "ownership_owner_user",
        "ownership_owner@example.com",
    )

    client.app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: user

    response = client.get(
        f"/api/v1/users/{user.id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == user.id


def test_user_cannot_access_another_user_resourceMB(
    client,
    db_session,
):

    current_user = create_ownership_test_userMB(
        db_session,
        "ownership_current_user",
        "ownership_current@example.com",
    )

    other_user = create_ownership_test_userMB(
        db_session,
        "ownership_other_user",
        "ownership_other@example.com",
    )

    client.app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: current_user

    response = client.get(
        f"/api/v1/users/{other_user.id}"
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You do not own this resource"
    )


def test_user_can_update_own_profileMB(
    client,
    db_session,
):

    user = create_ownership_test_userMB(
        db_session,
        "ownership_profile_user",
        "ownership_profile@example.com",
    )

    client.app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: user

    response = client.put(
        "/api/v1/users/me/profile",
        json={
            "bio": "My personal profile",
            "phone_number": "123456789",
        },
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == user.id
    assert response.json()["bio"] == "My personal profile"
