"""Request and response models for the A2UI generation REST API.

These must match the models in Archon's a2ui_models.py.
"""

from typing import Any

from pydantic import BaseModel, Field


class A2UIGenerationRequest(BaseModel):
    """Request payload from Archon."""
    content: str = Field(description="Raw content to render (markdown, text, etc.)")
    context: str | None = Field(None, description="Usage context, e.g. 'workflow_approval'")
    content_type: str | None = Field(None, description="Content category, e.g. 'plan_review'")


class A2UIComponentResponse(BaseModel):
    """Single A2UI component specification in the response."""
    type: str = Field(description="Component type, e.g. 'a2ui.StatCard'")
    id: str = Field(description="Unique component ID")
    props: dict[str, Any] = Field(default_factory=dict)
    children: list["A2UIComponentResponse"] | None = None
    layout: dict[str, Any] | None = None
    zone: str | None = None
    styling: dict[str, Any] | None = None


class A2UIGenerationResponse(BaseModel):
    """Response payload to Archon."""
    components: list[A2UIComponentResponse]
    analysis: dict[str, Any] | None = Field(
        None,
        description="Content analysis metadata (content_type, structure, suggested_layout)",
    )
