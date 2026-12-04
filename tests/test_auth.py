from .conftest import register_and_login


def test_signup_success(client):
    resp = client.post(
        "/auth/signup", json={"email": "Bob@Demo.com", "password": "password123"}
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "bob@demo.com"  # normalised to lowercase
    assert "password" not in body and "hashed_password" not in body


def test_signup_duplicate_email(client):
    payload = {"email": "bob@demo.com", "password": "password123"}
    client.post("/auth/signup", json=payload)
    resp = client.post("/auth/signup", json=payload)
    assert resp.status_code == 409


def test_signup_rejects_short_password_and_bad_email(client):
    assert client.post(
        "/auth/signup", json={"email": "bob@demo.com", "password": "short"}
    ).status_code == 422
    assert client.post(
        "/auth/signup", json={"email": "not-an-email", "password": "password123"}
    ).status_code == 422


def test_login_success_and_me(client):
    headers = register_and_login(client)
    resp = client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "alice@demo.com"


def test_login_wrong_password(client):
    client.post("/auth/signup", json={"email": "bob@demo.com", "password": "password123"})
    resp = client.post(
        "/auth/login", data={"username": "bob@demo.com", "password": "wrong-password"}
    )
    assert resp.status_code == 401


def test_protected_routes_require_token(client):
    assert client.get("/expenses").status_code == 401
    assert client.get(
        "/expenses", headers={"Authorization": "Bearer not-a-real-token"}
    ).status_code == 401
