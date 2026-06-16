"""
Tests for children, lessons, and practice endpoints.
"""
import pytest


@pytest.mark.asyncio
async def test_create_child(client, auth_headers):
    resp = await client.post("/api/children", json={
        "name": "Aarav",
        "age": 8,
        "preferred_language": "hi",
        "avatar_emoji": "🧒",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Aarav"
    assert data["preferred_language"] == "hi"
    return data["id"]


@pytest.mark.asyncio
async def test_list_children(client, auth_headers):
    resp = await client.get("/api/children", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_create_child_invalid_age(client, auth_headers):
    resp = await client.post("/api/children", json={
        "name": "Too Old",
        "age": 25,
        "preferred_language": "en",
    }, headers=auth_headers)
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_text_processing(client, auth_headers):
    resp = await client.post("/api/ocr/text", json={
        "text": "Hello! This is a test sentence.",
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "text" in data
    assert data["language"] == "en"


@pytest.mark.asyncio
async def test_text_processing_html_cleanup(client, auth_headers):
    resp = await client.post("/api/ocr/text", json={
        "text": "<p>Hello <b>World</b></p>",
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert "<p>" not in resp.json()["text"]


@pytest.mark.asyncio
async def test_translation_languages(client, auth_headers):
    resp = await client.get("/api/translate/languages", headers=auth_headers)
    assert resp.status_code == 200
    assert "supported_pairs" in resp.json()


@pytest.mark.asyncio
async def test_practice_start(client, auth_headers):
    # First create a child
    child_resp = await client.post("/api/children", json={
        "name": "TestChild", "age": 7, "preferred_language": "en"
    }, headers=auth_headers)
    child_id = child_resp.json()["id"]

    resp = await client.post("/api/practice/start", json={
        "child_id": child_id,
        "text": "The cat sat on the mat",
        "language": "en",
        "source_type": "manual",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert "session_id" in data
    assert data["word_count"] > 0
