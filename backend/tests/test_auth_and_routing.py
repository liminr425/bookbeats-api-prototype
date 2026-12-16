def test_register_returns_token_and_can_access_me(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "New.User@example.com", "password": "password123"},
    )

    assert response.status_code == 201, response.text
    data = response.json()["data"]
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "new.user@example.com"

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me.status_code == 200, me.text
    assert me.json()["data"]["email"] == "new.user@example.com"


def test_login_returns_token(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "password123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "LOGIN@example.com", "password": "password123"},
    )

    assert response.status_code == 200, response.text
    assert response.json()["data"]["access_token"]
