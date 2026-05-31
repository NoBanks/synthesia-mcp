markdown
# synthesia-mcp

MCP server for [Synthesia](https://www.synthesia.io/) REST API — the AI video generation platform used by 60K+ enterprise customers.

## Overview

`synthesia-mcp` exposes 8 tools for AI agents to:

- **Create AI-generated videos** from scripts or templates (env-gated)
- **Inspect videos** — get individual videos, list videos
- **Manage templates** — list and retrieve templates
- **List avatars and voices** available in your Synthesia account
- **List webhooks** configured in your account

Video creation is gated behind the `SYNTHESIA_ALLOW_CREATE=true` environment variable because it consumes the operator's video budget / minutes quota.

## Installation
