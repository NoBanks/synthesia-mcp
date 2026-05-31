"""Pydantic schemas for Synthesia MCP server."""

from typing import Annotated, Any

from pydantic import BaseModel, Field


class CreateVideoInput(BaseModel):
    """Input schema for creating a new video."""

    title: Annotated[str, Field(description="Title of the video")]
    input: Annotated[
        list[dict[str, Any]],
        Field(description="Script slots for the video, each containing avatar and voice settings"),
    ]
    template_id: Annotated[
        str | None,
        Field(default=None, description="Optional template ID to base the video on"),
    ]
    test: Annotated[
        bool,
        Field(default=True, description="If true, creates a test video that doesn't count against quota"),
    ]
    visibility: Annotated[
        str | None,
        Field(default=None, description="Visibility setting for the video"),
    ]
    callback_id: Annotated[
        str | None,
        Field(default=None, description="Optional callback ID for webhook notifications"),
    ]

    model_config = {"extra": "forbid"}


class GetVideoInput(BaseModel):
    """Input schema for retrieving a video."""

    id: Annotated[str, Field(description="The unique identifier of the video")]

    model_config = {"extra": "forbid"}


class ListVideosInput(BaseModel):
    """Input schema for listing videos."""

    limit: Annotated[int, Field(default=50, ge=1, le=100, description="Maximum number of videos to return")]
    offset: Annotated[int, Field(default=0, ge=0, description="Number of videos to skip")]

    model_config = {"extra": "forbid"}


class ListTemplatesInput(BaseModel):
    """Input schema for listing templates."""

    limit: Annotated[int, Field(default=50, ge=1, le=100, description="Maximum number of templates to return")]

    model_config = {"extra": "forbid"}


class GetTemplateInput(BaseModel):
    """Input schema for retrieving a template."""

    id: Annotated[str, Field(description="The unique identifier of the template")]

    model_config = {"extra": "forbid"}


class ListAvatarsInput(BaseModel):
    """Input schema for listing avatars."""

    model_config = {"extra": "forbid"}


class ListVoicesInput(BaseModel):
    """Input schema for listing voices."""

    model_config = {"extra": "forbid"}


class ListWebhooksInput(BaseModel):
    """Input schema for listing webhooks."""

    model_config = {"extra": "forbid"}
