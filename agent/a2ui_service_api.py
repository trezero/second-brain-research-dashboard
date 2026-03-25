"""A2UI Generation REST API.

Exposes the Second Brain's component generation pipeline
as a synchronous REST endpoint for Archon integration.
"""

import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from a2ui_request_models import (
    A2UIComponentResponse,
    A2UIGenerationRequest,
    A2UIGenerationResponse,
)
from llm_orchestrator import orchestrate_dashboard_with_llm_list

logger = logging.getLogger(__name__)

A2UI_MAX_COMPONENTS = int(os.getenv("A2UI_MAX_COMPONENTS", "20"))
A2UI_TIMEOUT = int(os.getenv("A2UI_TIMEOUT", "10"))

app = FastAPI(title="Trinity A2UI Generation Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    """Health check for Docker and Archon availability probes."""
    return {"status": "ok", "service": "trinity-a2ui"}


@app.post("/api/a2ui/generate", response_model=A2UIGenerationResponse)
async def generate_components(request: A2UIGenerationRequest):
    """Generate A2UI components from raw content.

    Pipeline (via orchestrate_dashboard_with_llm_list):
    1. Parse markdown structure
    2. Analyze content with LLM
    3. Select layout with LLM
    4. Generate component specs with LLM
    5. Build A2UI components
    """
    try:
        raw_components = await orchestrate_dashboard_with_llm_list(request.content)

        # Cap at max components
        if len(raw_components) > A2UI_MAX_COMPONENTS:
            raw_components = raw_components[:A2UI_MAX_COMPONENTS]

        # Convert internal A2UIComponent to response format
        components = [
            A2UIComponentResponse(
                type=c.type,
                id=c.id,
                props=c.props,
                children=None,  # Flat component list, no nesting
                layout=c.layout,
                zone=c.zone,
                styling=None,
            )
            for c in raw_components
        ]

        return A2UIGenerationResponse(
            components=components,
            analysis=None,
        )
    except Exception as e:
        logger.error(f"A2UI generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail={"error": str(e)})
