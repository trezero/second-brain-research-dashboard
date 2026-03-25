"""Tests for A2UI Service API endpoints.

Tests /health and POST /api/a2ui/generate with mocked LLM calls.
"""

import pytest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from a2ui_service_api import app
from a2ui_generator import A2UIComponent


client = TestClient(app)


class TestHealthEndpoint:
    def test_health_returns_ok(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "trinity-a2ui"


class TestGenerateEndpoint:
    def test_generate_requires_content(self):
        response = client.post("/api/a2ui/generate", json={})
        assert response.status_code == 422  # Validation error

    @patch("a2ui_service_api.orchestrate_dashboard_with_llm_list")
    def test_generate_returns_components(self, mock_orchestrate):
        mock_orchestrate.return_value = [
            A2UIComponent(
                type="a2ui.StatCard",
                id="stat-1",
                props={"value": "42", "label": "Items"},
            ),
            A2UIComponent(
                type="a2ui.TLDR",
                id="tldr-1",
                props={"content": "A summary"},
            ),
        ]

        response = client.post(
            "/api/a2ui/generate",
            json={
                "content": "## Plan\n\n1. Do stuff",
                "context": "workflow_approval",
                "content_type": "plan_review",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "components" in data
        assert len(data["components"]) == 2
        assert data["components"][0]["type"] == "a2ui.StatCard"
        assert data["components"][0]["id"] == "stat-1"
        assert data["components"][0]["props"]["value"] == "42"

    @patch("a2ui_service_api.orchestrate_dashboard_with_llm_list")
    def test_generate_caps_max_components(self, mock_orchestrate):
        # Generate more than A2UI_MAX_COMPONENTS (default 20)
        mock_orchestrate.return_value = [
            A2UIComponent(
                type="a2ui.StatCard",
                id=f"stat-{i}",
                props={"value": str(i)},
            )
            for i in range(30)
        ]

        response = client.post(
            "/api/a2ui/generate",
            json={"content": "# Test"},
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["components"]) <= 20

    @patch("a2ui_service_api.orchestrate_dashboard_with_llm_list")
    def test_generate_handles_pipeline_error(self, mock_orchestrate):
        mock_orchestrate.side_effect = Exception("LLM API error")

        response = client.post(
            "/api/a2ui/generate",
            json={"content": "# Test"},
        )

        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert "error" in data["detail"]

    @patch("a2ui_service_api.orchestrate_dashboard_with_llm_list")
    def test_generate_returns_layout_and_zone(self, mock_orchestrate):
        mock_orchestrate.return_value = [
            A2UIComponent(
                type="a2ui.ExecutiveSummary",
                id="es-1",
                props={"title": "Overview"},
                layout={"width": "full"},
                zone="hero",
            ),
        ]

        response = client.post(
            "/api/a2ui/generate",
            json={"content": "# Overview\nSummary here"},
        )

        assert response.status_code == 200
        comp = response.json()["components"][0]
        assert comp["layout"] == {"width": "full"}
        assert comp["zone"] == "hero"

    @patch("a2ui_service_api.orchestrate_dashboard_with_llm_list")
    def test_generate_empty_result(self, mock_orchestrate):
        mock_orchestrate.return_value = []

        response = client.post(
            "/api/a2ui/generate",
            json={"content": "# Empty"},
        )

        assert response.status_code == 200
        assert response.json()["components"] == []
