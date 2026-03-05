import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_client(client: AsyncClient, auth_headers: dict):
    resp = await client.post(
        "/api/clients",
        json={
            "name": "Acme Corp",
            "status": "active",
            "primary_contact": "John Doe",
            "contact_email": "john@acme.com",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Acme Corp"
    assert data["status"] == "active"


@pytest.mark.asyncio
async def test_list_clients(client: AsyncClient, auth_headers: dict):
    # Create a client first
    await client.post(
        "/api/clients",
        json={"name": "List Test Client"},
        headers=auth_headers,
    )

    resp = await client.get("/api/clients", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_get_client(client: AsyncClient, auth_headers: dict):
    create_resp = await client.post(
        "/api/clients",
        json={"name": "Get Test Client"},
        headers=auth_headers,
    )
    client_id = create_resp.json()["id"]

    resp = await client.get(f"/api/clients/{client_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Get Test Client"


@pytest.mark.asyncio
async def test_update_client(client: AsyncClient, auth_headers: dict):
    create_resp = await client.post(
        "/api/clients",
        json={"name": "Update Test"},
        headers=auth_headers,
    )
    client_id = create_resp.json()["id"]

    resp = await client.patch(
        f"/api/clients/{client_id}",
        json={"name": "Updated Name", "status": "churned"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated Name"
    assert resp.json()["status"] == "churned"


@pytest.mark.asyncio
async def test_delete_client(client: AsyncClient, auth_headers: dict):
    create_resp = await client.post(
        "/api/clients",
        json={"name": "Delete Test"},
        headers=auth_headers,
    )
    client_id = create_resp.json()["id"]

    resp = await client.delete(f"/api/clients/{client_id}", headers=auth_headers)
    assert resp.status_code == 204

    get_resp = await client.get(f"/api/clients/{client_id}", headers=auth_headers)
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_client_pagination(client: AsyncClient, auth_headers: dict):
    # Create multiple clients
    for i in range(5):
        await client.post(
            "/api/clients",
            json={"name": f"Paginated Client {i}"},
            headers=auth_headers,
        )

    resp = await client.get(
        "/api/clients?page=1&page_size=2",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2
