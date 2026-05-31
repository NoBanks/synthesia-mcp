"""Synthesia API client for the MCP server."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_API_BASE = "https://api.synthesia.io"
DEFAULT_TIMEOUT = 60.0


class SynthesiaAPIError(Exception):
    """Exception raised when the Synthesia API returns an error."""

    def __init__(self, status_code: int, message: str, response_data: dict[str, Any] | None = None):
        self.status_code = status_code
        self.message = message
        self.response_data = response_data
        super().__init__(f"Synthesia API error ({status_code}): {message}")


class SynthesiaClient:
    """Async client for the Synthesia REST API."""

    def __init__(
        self,
        api_key: str | None = None,
        api_base: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        """Initialize the Synthesia client.

        Args:
            api_key: Synthesia API key. Defaults to SYNTHESIA_API_KEY env var.
            api_base: Base URL for the API. Defaults to SYNTHESIA_API_BASE env var
                or https://api.synthesia.io.
            timeout: Request timeout in seconds. Defaults to 60.
        """
        self.api_key = api_key or os.environ.get("SYNTHESIA_API_KEY", "")
        if not self.api_key:
            raise ValueError("API key is required. Set SYNTHESIA_API_KEY environment variable.")

        self.api_base = api_base or os.environ.get("SYNTHESIA_API_BASE", DEFAULT_API_BASE).rstrip("/")
        self.timeout = timeout

        self._client = httpx.AsyncClient(
            base_url=self.api_base,
            timeout=httpx.Timeout(timeout),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make an HTTP request to the Synthesia API.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            **kwargs: Additional arguments to pass to httpx request.

        Returns:
            Parsed JSON response.

        Raises:
            SynthesiaAPIError: If the API returns an error status code.
        """
        url = f"{self.api_base}{path}"
        response = await self._client.request(method, path, **kwargs)

        if not response.is_success:
            try:
                error_data = response.json()
                error_message = error_data.get("message", error_data.get("error", "Unknown error"))
            except Exception:
                error_message = response.text or "Unknown error"

            raise SynthesiaAPIError(
                status_code=response.status_code,
                message=error_message,
                response_data=response.json() if response.content else None,
            )

        return response.json()

    # Video endpoints

    async def create_video(
        self,
        title: str,
        input: list[dict[str, Any]],
        template_id: str | None = None,
        test: bool = True,
        visibility: str | None = None,
        callback_id: str | None = None,
    ) -> dict[str, Any]:
        """Create a new AI video.

        Args:
            title: Title of the video.
            input: List of script slots defining the video content.
            template_id: Optional template ID to use.
            test: Whether this is a test video (default True).
            visibility: Optional visibility setting.
            callback_id: Optional callback ID for webhook notifications.

        Returns:
            Video creation response with ID and status.
        """
        payload: dict[str, Any] = {
            "title": title,
            "input": input,
            "test": test,
        }
        if template_id:
            payload["templateId"] = template_id
        if visibility:
            payload["visibility"] = visibility
        if callback_id:
            payload["callbackId"] = callback_id

        return await self._request("POST", "/v2/videos", json=payload)

    async def get_video(self, video_id: str) -> dict[str, Any]:
        """Get a video by ID.

        Args:
            video_id: The video ID.

        Returns:
            Video details.
        """
        return await self._request("GET", f"/v2/videos/{video_id}")

    async def list_videos(self, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        """List videos.

        Args:
            limit: Maximum number of videos to return (default 50).
            offset: Number of videos to skip (default 0).

        Returns:
            Paginated list of videos.
        """
        return await self._request("GET", "/v2/videos", params={"limit": limit, "offset": offset})

    # Template endpoints

    async def list_templates(self, limit: int = 50) -> dict[str, Any]:
        """List templates.

        Args:
            limit: Maximum number of templates to return (default 50).

        Returns:
            List of templates.
        """
        return await self._request("GET", "/v2/templates", params={"limit": limit})

    async def get_template(self, template_id: str) -> dict[str, Any]:
        """Get a template by ID.

        Args:
            template_id: The template ID.

        Returns:
            Template details.
        """
        return await self._request("GET", f"/v2/templates/{template_id}")

    # Avatar and voice endpoints

    async def list_avatars(self) -> dict[str, Any]:
        """List available avatars.

        Returns:
            List of available avatars.
        """
        return await self._request("GET", "/v2/avatars")

    async def list_voices(self) -> dict[str, Any]:
        """List available voices.

        Returns:
            List of available voices.
        """
        return await self._request("GET", "/v2/voices")

    # Webhook endpoints

    async def list_webhooks(self) -> dict[str, Any]:
        """List webhooks.

        Returns:
            List of configured webhooks.
        """
        return await self._request("GET", "/v2/webhooks")
