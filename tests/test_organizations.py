import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_org(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/org", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data
    assert "name" in data
    assert "slug" in data


@pytest.mark.asyncio
async def test_update_org(client: AsyncClient, auth_headers: dict):
    resp = await client.patch(
        "/api/org",
        json={"name": "Updated Org Name"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated Org Name"


@pytest.mark.asyncio
async def test_list_members(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/org/members", headers=auth_headers)
    assert resp.status_code == 200
    members = resp.json()
    assert len(members) >= 1  # At least the owner


@pytest.mark.asyncio
async def test_org_isolation(client: AsyncClient):
    """Users from org A cannot see org B's data."""
    # Register two users in different orgs
    resp1 = await client.post(
        "/api/auth/register",
        json={
            "email": "orgA@example.com",
            "password": "pass123",
            "full_name": "User A",
            "org_name": "Org A",
        },
    )
    headers_a = {"Authorization": f"Bearer {resp1.json()['access_token']}"}

    resp2 = await client.post(
        "/api/auth/register",
        json={
            "email": "orgB@example.com",
            "password": "pass123",
            "full_name": "User B",
            "org_name": "Org B",
        },
    )
    headers_b = {"Authorization": f"Bearer {resp2.json()['access_token']}"}

    # User A creates a client
    client_resp = await client.post(
        "/api/clients",
        json={"name": "Org A Client"},
        headers=headers_a,
    )
    assert client_resp.status_code == 201
    client_id = client_resp.json()["id"]

    # User B cannot see it
    get_resp = await client.get(f"/api/clients/{client_id}", headers=headers_b)
    assert get_resp.status_code == 404
