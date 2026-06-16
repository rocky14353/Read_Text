"""
Tests for authentication endpoints.
"""
import pytest


@pytest.mark.asyncio
async def test_register_success(client):
    resp = await client.post("/api/auth/register", json={
        "email": "parent1@test.com",
        "password": "SecurePass1",
        "full_name": "Test Parent",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "parent1@test.com"
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    body = {"email": "dup@test.com", "password": "SecurePass1", "full_name": "A"}
    await client.post("/api/auth/register", json=body)
    resp = await client.post("/api/auth/register", json=body)
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_register_weak_password(client):
    resp = await client.post("/api/auth/register", json={
        "email": "weak@test.com",
        "password": "abc",
        "full_name": "Weak",
    })
    assert resp.status_code in (400, 422)


@pytest.mark.asyncio
async def test_login_success(client):
    await client.post("/api/auth/register", json={
        "email": "logintest@test.com", "password": "ValidPass1", "full_name": "Login"
    })
    resp = await client.post("/api/auth/login", json={
        "email": "logintest@test.com", "password": "ValidPass1"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/auth/register", json={
        "email": "wrongpw@test.com", "password": "ValidPass1", "full_name": "Wrong"
    })
    resp = await client.post("/api/auth/login", json={
        "email": "wrongpw@test.com", "password": "WrongPass1"
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me(client, auth_headers):
    resp = await client.get("/api/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert "email" in resp.json()


@pytest.mark.asyncio
async def test_health_check(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"
