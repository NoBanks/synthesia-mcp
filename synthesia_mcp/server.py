"""Synthesia AI Video MCP Server."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import SynthesiaClient, SynthesiaAPIError
from .schemas import (
    CreateVideoInput,
    GetVideoInput,
    ListVideosInput,
    ListTemplatesInput,
    GetTemplateInput,
    ListAvatarsInput,
    ListVoicesInput,
    ListWebhooksInput,
)


APP_NAME = "synthesia-mcp"
server = Server(APP_NAME)


def _check_create_enabled() -> tuple[bool, str | None]:
    enabled = os.environ.get("SYNTHESIA_ALLOW_CREATE", "false")
    if enabled.lower() != "true":
        return False, "create_disabled"
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="create_video", description="Generate a new AI video from a script or template. Gated by SYNTHESIA_ALLOW_CREATE=true because video creation consumes the operator's quota / minutes.", inputSchema={"type": "object", "properties": {"title": {"type": "string", "minLength": 1}, "input": {"type": "array", "items": {"type": "object"}, "description": "Script slots (each item is one scene)"}, "template_id": {"type": "string"}, "test": {"type": "boolean", "description": "Test mode default true (no minutes consumed)"}, "visibility": {"type": "string"}, "callback_id": {"type": "string"}}, "required": ["title"]}),
        Tool(name="get_video", description="Get full metadata for a single video by id, including status, download URL, duration.", inputSchema={"type": "object", "properties": {"id": {"type": "string", "minLength": 1}}, "required": ["id"]}),
        Tool(name="list_videos", description="List videos on the operator's Synthesia account.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 100}, "offset": {"type": "integer", "minimum": 0}}, "required": []}),
        Tool(name="list_templates", description="Inventory video templates available to the operator.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 100}}, "required": []}),
        Tool(name="get_template", description="Get full metadata for a single template by id.", inputSchema={"type": "object", "properties": {"id": {"type": "string", "minLength": 1}}, "required": ["id"]}),
        Tool(name="list_avatars", description="Inventory available AI avatars.", inputSchema={"type": "object", "properties": {}, "required": []}),
        Tool(name="list_voices", description="Inventory available voices.", inputSchema={"type": "object", "properties": {}, "required": []}),
        Tool(name="list_webhooks", description="List configured webhooks on the operator's account.", inputSchema={"type": "object", "properties": {}, "required": []}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = SynthesiaClient()
    try:
        if name == "create_video":
            enabled, error = _check_create_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "SYNTHESIA_ALLOW_CREATE must be set to 'true' to enable video creation. Video generation consumes the operator's quota."}))]
            validated = CreateVideoInput(**arguments)
            result = await client.create_video(title=validated.title, input=validated.input, template_id=validated.template_id, test=validated.test, visibility=validated.visibility, callback_id=validated.callback_id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_video":
            validated = GetVideoInput(**arguments)
            result = await client.get_video(video_id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_videos":
            validated = ListVideosInput(**arguments)
            result = await client.list_videos(limit=validated.limit, offset=validated.offset)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_templates":
            validated = ListTemplatesInput(**arguments)
            result = await client.list_templates(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_template":
            validated = GetTemplateInput(**arguments)
            result = await client.get_template(template_id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_avatars":
            _ = ListAvatarsInput(**arguments)
            result = await client.list_avatars()
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_voices":
            _ = ListVoicesInput(**arguments)
            result = await client.list_voices()
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_webhooks":
            _ = ListWebhooksInput(**arguments)
            result = await client.list_webhooks()
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except SynthesiaAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": "synthesia_api_error", "status_code": e.status_code, "message": e.message}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
