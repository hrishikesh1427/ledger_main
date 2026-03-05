import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register(client: AsyncClient):
    resp = await client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "securepass123",
            "full_name": "New User",
            "org_name": "New Org",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    payload = {
        "email": "duplicate@example.com",
        "password": "securepass123",
        "full_name": "User One",
        "org_name": "Org One",
    }
    resp1 = await client.post("/api/auth/register", json=payload)
    assert resp1.status_code == 200

    resp2 = await client.post("/api/auth/register", json=payload)
    assert resp2.status_code == 409


@pytest.mark.asyncio
async def test_login(client: AsyncClient):
    # Register first
    await client.post(
        "/api/auth/register",
        json={
            "email": "loginuser@example.com",
            "password": "mypassword",
            "full_name": "Login User",
            "org_name": "Login Org",
        },
    )

    # Login
    resp = await client.post(
        "/api/auth/login",
        json={"email": "loginuser@example.com", "password": "mypassword"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "wrongpass@example.com",
            "password": "correct",
            "full_name": "User",
            "org_name": "Org",
        },
    )
    resp = await client.post(
        "/api/auth/login",
        json={"email": "wrongpass@example.com", "password": "incorrect"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient):
    reg_resp = await client.post(
        "/api/auth/register",
        json={
            "email": "refresh@example.com",
            "password": "pass123",
            "full_name": "Refresh User",
            "org_name": "Refresh Org",
        },
    )
    refresh_token = reg_resp.json()["refresh_token"]

    resp = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_protected_endpoint_no_auth(client: AsyncClient):
    resp = await client.get("/api/org")
    assert resp.status_code in (401, 403)
