"""Tests for A2UI request/response models.

Validates Pydantic models serialize/deserialize correctly
and match the format Archon's A2UIClient expects.
"""

import pytest
from a2ui_request_models import (
    A2UIComponentResponse,
    A2UIGenerationRequest,
    A2UIGenerationResponse,
)


class TestA2UIGenerationRequest:
    def test_minimal_request(self):
        req = A2UIGenerationRequest(content="# Hello World")
        assert req.content == "# Hello World"
        assert req.context is None
        assert req.content_type is None

    def test_full_request(self):
        req = A2UIGenerationRequest(
            content="## Plan\n\n1. Add auth",
            context="workflow_approval",
            content_type="plan_review",
        )
        assert req.context == "workflow_approval"
        assert req.content_type == "plan_review"

    def test_request_serialization(self):
        req = A2UIGenerationRequest(
            content="test",
            context="workflow_approval",
        )
        data = req.model_dump()
        assert data == {
            "content": "test",
            "context": "workflow_approval",
            "content_type": None,
        }

    def test_request_from_dict(self):
        data = {"content": "# Test", "context": "chat"}
        req = A2UIGenerationRequest.model_validate(data)
        assert req.content == "# Test"
        assert req.context == "chat"


class TestA2UIComponentResponse:
    def test_minimal_component(self):
        comp = A2UIComponentResponse(
            type="a2ui.StatCard",
            id="stat-1",
            props={"value": "42", "label": "Count"},
        )
        assert comp.type == "a2ui.StatCard"
        assert comp.id == "stat-1"
        assert comp.children is None
        assert comp.layout is None
        assert comp.zone is None
        assert comp.styling is None

    def test_full_component(self):
        comp = A2UIComponentResponse(
            type="a2ui.Section",
            id="sec-1",
            props={"title": "Overview"},
            children=[
                A2UIComponentResponse(
                    type="a2ui.StatCard",
                    id="stat-1",
                    props={"value": "10"},
                )
            ],
            layout={"width": "full"},
            zone="hero",
            styling={"background": "dark"},
        )
        assert len(comp.children) == 1
        assert comp.children[0].type == "a2ui.StatCard"
        assert comp.layout == {"width": "full"}
        assert comp.zone == "hero"
        assert comp.styling == {"background": "dark"}

    def test_component_serialization_roundtrip(self):
        comp = A2UIComponentResponse(
            type="a2ui.CodeBlock",
            id="cb-1",
            props={"language": "python", "code": "print('hello')"},
            layout={"width": "full"},
            zone="content",
        )
        data = comp.model_dump()
        restored = A2UIComponentResponse.model_validate(data)
        assert restored.type == comp.type
        assert restored.props == comp.props


class TestA2UIGenerationResponse:
    def test_response_with_components(self):
        resp = A2UIGenerationResponse(
            components=[
                A2UIComponentResponse(
                    type="a2ui.TLDR",
                    id="tldr-1",
                    props={"content": "Summary here"},
                    zone="hero",
                ),
                A2UIComponentResponse(
                    type="a2ui.StatCard",
                    id="stat-1",
                    props={"value": "5", "label": "Files"},
                    zone="metrics",
                ),
            ],
            analysis={
                "content_type": "plan",
                "structure": {"headings": 3},
                "suggested_layout": "dashboard",
            },
        )
        assert len(resp.components) == 2
        assert resp.analysis["content_type"] == "plan"

    def test_response_without_analysis(self):
        resp = A2UIGenerationResponse(
            components=[
                A2UIComponentResponse(
                    type="a2ui.StatCard",
                    id="stat-1",
                    props={},
                )
            ],
        )
        assert resp.analysis is None

    def test_empty_components(self):
        resp = A2UIGenerationResponse(components=[])
        assert resp.components == []

    def test_response_json_matches_archon_format(self):
        """Verify JSON output matches what Archon's A2UIClient.generate() expects."""
        resp = A2UIGenerationResponse(
            components=[
                A2UIComponentResponse(
                    type="a2ui.ExecutiveSummary",
                    id="es-001",
                    props={
                        "title": "Rate Limiting Plan",
                        "summary": "Adds rate limiting to API",
                        "highlights": ["3 files", "Redis-backed"],
                    },
                    zone="hero",
                )
            ],
            analysis={"content_type": "plan", "suggested_layout": "dashboard"},
        )
        data = resp.model_dump()

        # Archon validates: components is a list, each has type, id, props
        assert isinstance(data["components"], list)
        comp = data["components"][0]
        assert "type" in comp
        assert "id" in comp
        assert "props" in comp
        assert isinstance(comp["props"], dict)
        # Optional fields present
        assert "children" in comp
        assert "layout" in comp
        assert "zone" in comp
        assert "styling" in comp
