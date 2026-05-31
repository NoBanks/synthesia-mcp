"""Smoke tests for synthesia-mcp."""

import os
from unittest.mock import patch

import pytest

from synthesia_mcp.schemas import (
    CreateVideoInput,
    GetVideoInput,
    ListVideosInput,
    ListTemplatesInput,
    GetTemplateInput,
    ListAvatarsInput,
    ListVoicesInput,
    ListWebhooksInput,
)
from synthesia_mcp.server import _check_create_enabled, list_tools
from synthesia_mcp.client import SynthesiaClient, SynthesiaAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("SYNTHESIA_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"create_video", "get_video", "list_videos", "list_templates", "get_template", "list_avatars", "list_voices", "list_webhooks"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 20


def test_create_video_minimal():
    inp = CreateVideoInput(title="Marketing intro", input=[{"avatar": "anna_costume1_cameraA", "script": "Hello world."}])
    assert inp.title == "Marketing intro"


def test_get_video_valid():
    inp = GetVideoInput(id="vid-abc-123")
    assert inp.id == "vid-abc-123"


def test_list_videos_default():
    inp = ListVideosInput()
    assert inp.limit == 50
    assert inp.offset == 0


def test_list_videos_paginated():
    inp = ListVideosInput(limit=25, offset=50)
    assert inp.limit == 25
    assert inp.offset == 50


def test_list_templates_default():
    assert ListTemplatesInput().limit == 50


def test_get_template_valid():
    inp = GetTemplateInput(id="tmpl-xyz")
    assert inp.id == "tmpl-xyz"


def test_list_avatars_empty():
    assert ListAvatarsInput() is not None


def test_list_voices_empty():
    assert ListVoicesInput() is not None


def test_list_webhooks_empty():
    assert ListWebhooksInput() is not None


def test_create_gate_disabled_default():
    enabled, err = _check_create_enabled()
    assert enabled is False
    assert err == "create_disabled"


def test_create_gate_enables_with_env():
    with patch.dict(os.environ, {"SYNTHESIA_ALLOW_CREATE": "true"}):
        enabled, err = _check_create_enabled()
        assert enabled is True
        assert err is None


def test_client_with_api_key():
    with patch.dict(os.environ, {"SYNTHESIA_API_KEY": "test-key"}, clear=True):
        client = SynthesiaClient()
        assert client is not None


def test_synthesia_api_error_carries_status_code():
    err = SynthesiaAPIError(status_code=403, message="forbidden")
    assert err.status_code == 403
    assert err.message == "forbidden"
