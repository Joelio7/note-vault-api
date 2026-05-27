from __future__ import annotations

import pytest
from httpx import AsyncClient


class TestCreateNote:
    async def test_returns_201(self, client: AsyncClient) -> None:
        response = await client.post(
            "/notes/", json={"content": "Hello world", "title": "Test"}
        )
        assert response.status_code == 201

    async def test_response_has_expected_fields(self, client: AsyncClient) -> None:
        response = await client.post(
            "/notes/", json={"content": "Hello world", "title": "Test"}
        )
        data = response.json()
        assert data["content"] == "Hello world"
        assert data["title"] == "Test"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.parametrize(
        "body, expected_status",
        [
            ({}, 422),
            ({"content": "Hello", "title": "   "}, 422),
            ({"content": "   ", "title": "Test"}, 422),
            ({"content": "x" * 10001, "title": "Test"}, 422),
            ({"content": "Hello"}, 422),
            ({"title": "Test"}, 422),
            ({"content": "Hello", "title": "x" * 256}, 422),
        ],
        ids=[
            "missing_both",
            "whitespace_title",
            "whitespace_content",
            "content_too_long",
            "missing_title",
            "missing_content",
            "title_too_long",
        ],
    )
    async def test_invalid_inputs_return_422(
        self,
        body: dict,
        expected_status: int,
        client: AsyncClient,
    ) -> None:
        response = await client.post("/notes/", json=body)
        assert response.status_code == expected_status
