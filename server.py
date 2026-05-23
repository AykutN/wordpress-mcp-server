#!/usr/bin/env python3
"""WordPress MCP Server with WP Abstracts Pro support.

Environment variables:
  WP_BASE_URL   - WordPress site URL (e.g. https://example.com)
  WP_USERNAME   - WordPress username or application-password login
  WP_PASSWORD   - WordPress application password
"""

import os
import sys
import json
from typing import Any
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

WP_BASE_URL = os.environ.get("WP_BASE_URL", "").rstrip("/")
WP_USERNAME = os.environ.get("WP_USERNAME", "")
WP_PASSWORD = os.environ.get("WP_PASSWORD", "")

server = Server("wordpress-mcp")


def wp_client() -> httpx.Client:
    """Return an authenticated httpx client for WordPress REST API."""
    auth = (WP_USERNAME, WP_PASSWORD) if WP_USERNAME else None
    return httpx.Client(auth=auth, timeout=30)


def api(method: str, path: str, **kwargs) -> Any:
    """Perform a WordPress REST API request and return parsed JSON."""
    url = f"{WP_BASE_URL}/wp-json{path}"
    with wp_client() as client:
        response = client.request(method, url, **kwargs)
        response.raise_for_status()
        if response.content:
            return response.json()
        return {}


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        # ── Posts ──────────────────────────────────────────────────────────
        types.Tool(
            name="wp_get_posts",
            description="List WordPress posts. Supports filtering by status, category, tag, author, search term, and pagination.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "default": "publish", "description": "Post status: publish, draft, pending, private, any"},
                    "per_page": {"type": "integer", "default": 10, "maximum": 100},
                    "page": {"type": "integer", "default": 1},
                    "search": {"type": "string"},
                    "categories": {"type": "string", "description": "Comma-separated category IDs"},
                    "tags": {"type": "string", "description": "Comma-separated tag IDs"},
                    "author": {"type": "integer"},
                    "orderby": {"type": "string", "default": "date"},
                    "order": {"type": "string", "enum": ["asc", "desc"], "default": "desc"},
                },
            },
        ),
        types.Tool(
            name="wp_get_post",
            description="Get a single WordPress post by ID.",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "integer"}},
                "required": ["id"],
            },
        ),
        types.Tool(
            name="wp_create_post",
            description="Create a new WordPress post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "excerpt": {"type": "string"},
                    "status": {"type": "string", "enum": ["publish", "draft", "pending", "private"], "default": "draft"},
                    "categories": {"type": "array", "items": {"type": "integer"}},
                    "tags": {"type": "array", "items": {"type": "integer"}},
                    "featured_media": {"type": "integer"},
                },
                "required": ["title"],
            },
        ),
        types.Tool(
            name="wp_update_post",
            description="Update an existing WordPress post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "excerpt": {"type": "string"},
                    "status": {"type": "string"},
                    "categories": {"type": "array", "items": {"type": "integer"}},
                    "tags": {"type": "array", "items": {"type": "integer"}},
                },
                "required": ["id"],
            },
        ),
        types.Tool(
            name="wp_delete_post",
            description="Delete a WordPress post (moves to trash by default).",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "force": {"type": "boolean", "default": False, "description": "Permanently delete instead of trashing"},
                },
                "required": ["id"],
            },
        ),
        # ── Pages ──────────────────────────────────────────────────────────
        types.Tool(
            name="wp_get_pages",
            description="List WordPress pages.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "default": "publish"},
                    "per_page": {"type": "integer", "default": 10},
                    "page": {"type": "integer", "default": 1},
                    "search": {"type": "string"},
                    "parent": {"type": "integer"},
                },
            },
        ),
        types.Tool(
            name="wp_create_page",
            description="Create a new WordPress page.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "status": {"type": "string", "enum": ["publish", "draft", "pending", "private"], "default": "draft"},
                    "parent": {"type": "integer"},
                    "template": {"type": "string"},
                },
                "required": ["title"],
            },
        ),
        # ── Taxonomy ───────────────────────────────────────────────────────
        types.Tool(
            name="wp_get_categories",
            description="List WordPress categories.",
            inputSchema={
                "type": "object",
                "properties": {
                    "per_page": {"type": "integer", "default": 50},
                    "search": {"type": "string"},
                    "hide_empty": {"type": "boolean", "default": False},
                },
            },
        ),
        types.Tool(
            name="wp_get_tags",
            description="List WordPress tags.",
            inputSchema={
                "type": "object",
                "properties": {
                    "per_page": {"type": "integer", "default": 50},
                    "search": {"type": "string"},
                    "hide_empty": {"type": "boolean", "default": False},
                },
            },
        ),
        # ── Media ──────────────────────────────────────────────────────────
        types.Tool(
            name="wp_get_media",
            description="List WordPress media library items.",
            inputSchema={
                "type": "object",
                "properties": {
                    "per_page": {"type": "integer", "default": 10},
                    "page": {"type": "integer", "default": 1},
                    "media_type": {"type": "string", "description": "image, video, audio, application"},
                    "search": {"type": "string"},
                },
            },
        ),
        # ── Users ──────────────────────────────────────────────────────────
        types.Tool(
            name="wp_get_users",
            description="List WordPress users (requires authentication).",
            inputSchema={
                "type": "object",
                "properties": {
                    "per_page": {"type": "integer", "default": 10},
                    "roles": {"type": "string", "description": "Comma-separated roles, e.g. editor,author"},
                    "search": {"type": "string"},
                },
            },
        ),
        # ── Comments ───────────────────────────────────────────────────────
        types.Tool(
            name="wp_get_comments",
            description="List WordPress comments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post": {"type": "integer", "description": "Filter by post ID"},
                    "status": {"type": "string", "default": "approve"},
                    "per_page": {"type": "integer", "default": 10},
                },
            },
        ),
        # ── WP Abstracts Pro ───────────────────────────────────────────────
        types.Tool(
            name="wpa_get_conferences",
            description="[WP Abstracts Pro] List conferences.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "default": "publish"},
                    "per_page": {"type": "integer", "default": 10},
                    "page": {"type": "integer", "default": 1},
                },
            },
        ),
        types.Tool(
            name="wpa_get_conference",
            description="[WP Abstracts Pro] Get a single conference by ID.",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "integer"}},
                "required": ["id"],
            },
        ),
        types.Tool(
            name="wpa_get_manuscripts",
            description="[WP Abstracts Pro] List submitted manuscripts/abstracts.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "default": "any", "description": "publish, pending, draft, any"},
                    "per_page": {"type": "integer", "default": 10},
                    "page": {"type": "integer", "default": 1},
                    "author": {"type": "integer", "description": "Filter by author user ID"},
                    "search": {"type": "string"},
                },
            },
        ),
        types.Tool(
            name="wpa_get_manuscript",
            description="[WP Abstracts Pro] Get a single manuscript/abstract by ID.",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "integer"}},
                "required": ["id"],
            },
        ),
        types.Tool(
            name="wpa_update_manuscript_status",
            description="[WP Abstracts Pro] Update the status of a manuscript (accept, reject, revision, etc.).",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "status": {
                        "type": "string",
                        "description": "WordPress post status or WP Abstracts custom status",
                    },
                    "comment": {"type": "string", "description": "Optional reviewer note to store in meta"},
                },
                "required": ["id", "status"],
            },
        ),
        types.Tool(
            name="wpa_get_reviews",
            description="[WP Abstracts Pro] List peer reviews.",
            inputSchema={
                "type": "object",
                "properties": {
                    "manuscript_id": {"type": "integer", "description": "Filter by manuscript post ID"},
                    "per_page": {"type": "integer", "default": 10},
                    "page": {"type": "integer", "default": 1},
                },
            },
        ),
        types.Tool(
            name="wpa_get_settings",
            description="[WP Abstracts Pro] Retrieve WP Abstracts plugin settings via the REST API.",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="wp_raw_request",
            description="Send a raw request to any WordPress REST API endpoint. Use when a specific endpoint is not covered by other tools.",
            inputSchema={
                "type": "object",
                "properties": {
                    "method": {"type": "string", "enum": ["GET", "POST", "PUT", "PATCH", "DELETE"], "default": "GET"},
                    "path": {"type": "string", "description": "Path after /wp-json, e.g. /wp/v2/posts or /wp-abstracts/v1/conferences"},
                    "params": {"type": "object", "description": "Query parameters for GET, or JSON body for POST/PUT/PATCH"},
                },
                "required": ["path"],
            },
        ),
    ]


# ---------------------------------------------------------------------------
# Tool handlers
# ---------------------------------------------------------------------------

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        result = _dispatch(name, arguments)
    except httpx.HTTPStatusError as exc:
        result = {"error": str(exc), "response": exc.response.text}
    except Exception as exc:
        result = {"error": type(exc).__name__, "message": str(exc)}

    return [types.TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]


def _dispatch(name: str, args: dict) -> Any:
    # ── Posts ────────────────────────────────────────────────────────────
    if name == "wp_get_posts":
        params = {k: v for k, v in args.items() if v is not None}
        return api("GET", "/wp/v2/posts", params=params)

    if name == "wp_get_post":
        return api("GET", f"/wp/v2/posts/{args['id']}")

    if name == "wp_create_post":
        return api("POST", "/wp/v2/posts", json=args)

    if name == "wp_update_post":
        post_id = args.pop("id")
        return api("PUT", f"/wp/v2/posts/{post_id}", json=args)

    if name == "wp_delete_post":
        post_id = args.pop("id")
        force = args.get("force", False)
        return api("DELETE", f"/wp/v2/posts/{post_id}", params={"force": force})

    # ── Pages ────────────────────────────────────────────────────────────
    if name == "wp_get_pages":
        return api("GET", "/wp/v2/pages", params=args)

    if name == "wp_create_page":
        return api("POST", "/wp/v2/pages", json=args)

    # ── Taxonomy ─────────────────────────────────────────────────────────
    if name == "wp_get_categories":
        return api("GET", "/wp/v2/categories", params=args)

    if name == "wp_get_tags":
        return api("GET", "/wp/v2/tags", params=args)

    # ── Media ────────────────────────────────────────────────────────────
    if name == "wp_get_media":
        return api("GET", "/wp/v2/media", params=args)

    # ── Users ────────────────────────────────────────────────────────────
    if name == "wp_get_users":
        return api("GET", "/wp/v2/users", params=args)

    # ── Comments ─────────────────────────────────────────────────────────
    if name == "wp_get_comments":
        return api("GET", "/wp/v2/comments", params=args)

    # ── WP Abstracts Pro ─────────────────────────────────────────────────
    if name == "wpa_get_conferences":
        # WP Abstracts registers the CPT as 'wpa_conference'; rest_base may vary.
        # Falls back to /wp-abstracts/v1 namespace if available.
        try:
            return api("GET", "/wp-abstracts/v1/conferences", params=args)
        except httpx.HTTPStatusError:
            return api("GET", "/wp/v2/wpa_conference", params=args)

    if name == "wpa_get_conference":
        try:
            return api("GET", f"/wp-abstracts/v1/conferences/{args['id']}")
        except httpx.HTTPStatusError:
            return api("GET", f"/wp/v2/wpa_conference/{args['id']}")

    if name == "wpa_get_manuscripts":
        try:
            return api("GET", "/wp-abstracts/v1/manuscripts", params=args)
        except httpx.HTTPStatusError:
            return api("GET", "/wp/v2/wpa_manuscript", params=args)

    if name == "wpa_get_manuscript":
        try:
            return api("GET", f"/wp-abstracts/v1/manuscripts/{args['id']}")
        except httpx.HTTPStatusError:
            return api("GET", f"/wp/v2/wpa_manuscript/{args['id']}")

    if name == "wpa_update_manuscript_status":
        manuscript_id = args["id"]
        payload: dict = {"status": args["status"]}
        if args.get("comment"):
            payload["meta"] = {"wpa_reviewer_comment": args["comment"]}
        try:
            return api("PUT", f"/wp-abstracts/v1/manuscripts/{manuscript_id}", json=payload)
        except httpx.HTTPStatusError:
            return api("PUT", f"/wp/v2/wpa_manuscript/{manuscript_id}", json=payload)

    if name == "wpa_get_reviews":
        params = {k: v for k, v in args.items() if v is not None}
        manuscript_id = params.pop("manuscript_id", None)
        if manuscript_id:
            params["post"] = manuscript_id
        try:
            return api("GET", "/wp-abstracts/v1/reviews", params=params)
        except httpx.HTTPStatusError:
            return api("GET", "/wp/v2/wpa_review", params=params)

    if name == "wpa_get_settings":
        return api("GET", "/wp-abstracts/v1/settings")

    # ── Raw ──────────────────────────────────────────────────────────────
    if name == "wp_raw_request":
        method = args.get("method", "GET").upper()
        path = args["path"]
        params_or_body = args.get("params", {})
        if method == "GET":
            return api(method, path, params=params_or_body)
        return api(method, path, json=params_or_body)

    raise ValueError(f"Unknown tool: {name}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

async def main():
    if not WP_BASE_URL:
        print("ERROR: WP_BASE_URL environment variable is not set.", file=sys.stderr)
        sys.exit(1)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
