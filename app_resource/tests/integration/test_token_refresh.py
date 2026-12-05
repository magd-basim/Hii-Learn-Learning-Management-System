def create_login_session(client, mark_user_verifiedMB):

    client.post(
        "/api/v1/auth/register",
        json={
            "username": "student01",
            "email": "student01@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali"
        }
    )

    # 1. تفعيل البريد هنا قبل طلب تسجيل الدخول
    mark_user_verifiedMB("student01@example.com")

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student01@example.com",
            "password": "StrongPassword123!"
        }
    )

    return response.json()


# 2. استقبال mark_user_verifiedMB وتمريرها للدالة المساعدة
def test_successful_token_refresh(client, mark_user_verifiedMB):

    tokens = create_login_session(client, mark_user_verifiedMB)

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"]
        }
    )

    assert response.status_code == 200

    new_tokens = response.json()

    assert new_tokens["access_token"] != tokens["access_token"]
    assert new_tokens["refresh_token"] != tokens["refresh_token"]


# 3. استقبال mark_user_verifiedMB وتمريرها للدالة المساعدة
def test_old_refresh_token_reuse(client, mark_user_verifiedMB):

    tokens = create_login_session(client, mark_user_verifiedMB)

    client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"]
        }
    )

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"]
        }
    )

    assert response.status_code == 401


def test_invalid_refresh_token(client):

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": "invalid.token.value"
        }
    )

    assert response.status_code == 401