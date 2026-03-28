from typing import Any

import httpx
from fastmcp import FastMCP

mcp = FastMCP("mcp-registry")

DEFAULT_REGISTRY_URL = "https://registry.modelcontextprotocol.io"
DEFAULT_LIMIT = 50
MAX_LIMIT = 100
MIN_LIMIT = 1
REQUEST_TIMEOUT = 30.0


def _get_client() -> httpx.Client:
    return httpx.Client(timeout=REQUEST_TIMEOUT)


def _build_url(registry_url: str, path: str) -> str:
    base = registry_url.rstrip("/")
    return f"{base}{path}"


def _clamp_limit(limit: int) -> int:
    return max(MIN_LIMIT, min(MAX_LIMIT, limit))


@mcp.tool()
def list_mcp_servers(
    limit: int = DEFAULT_LIMIT,
    cursor: str | None = None,
    registry_url: str = DEFAULT_REGISTRY_URL,
) -> dict[str, Any]:
    """List MCP servers from the MCP Registry with pagination support.

    Args:
        limit: Maximum number of servers to return (1-100, default: 50).
        cursor: Pagination cursor for retrieving next set of results.
        registry_url: Base URL of the MCP Registry API (default: production).

    Returns:
        A dict containing 'servers' (list of server objects) and 'next_cursor'
        (cursor for next page, or null if no more pages).
    """
    limit = _clamp_limit(limit)

    params: dict[str, str | int] = {"limit": limit}
    if cursor:
        params["cursor"] = cursor

    client = _get_client()
    try:
        url = _build_url(registry_url, "/v1/servers")
        response = client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        servers = data.get("servers", [])
        next_cursor = data.get("nextCursor")

        return {
            "servers": servers,
            "next_cursor": next_cursor,
        }
    except httpx.HTTPStatusError as e:
        return {
            "error": f"HTTP error: {e.response.status_code}",
            "detail": e.response.text,
        }
    except httpx.RequestError as e:
        return {"error": "Request failed", "detail": str(e)}
    finally:
        client.close()


@mcp.tool()
def search_mcp_servers(
    query: str,
    limit: int = DEFAULT_LIMIT,
    registry_url: str = DEFAULT_REGISTRY_URL,
) -> dict[str, Any]:
    """Search for MCP servers by name or keywords.

    Args:
        query: Search query string.
        limit: Maximum number of results (1-100, default: 50).
        registry_url: Base URL of the MCP Registry API (default: production).

    Returns:
        A dict containing matching servers.
    """
    limit = _clamp_limit(limit)

    result = list_mcp_servers(limit=limit, registry_url=registry_url)

    if "error" in result:
        return result

    servers = result.get("servers", [])

    if not query:
        return {"servers": servers, "count": len(servers)}

    query_lower = query.lower()
    filtered = [
        server
        for server in servers
        if query_lower in server.get("name", "").lower()
        or query_lower in server.get("displayName", "").lower()
        or query_lower in server.get("description", "").lower()
        or any(query_lower in kw.lower() for kw in server.get("keywords", []))
    ]

    return {"servers": filtered, "count": len(filtered)}


@mcp.tool()
def get_mcp_server(
    name: str,
    registry_url: str = DEFAULT_REGISTRY_URL,
) -> dict[str, Any]:
    """Get detailed information about a specific MCP server by name.

    Args:
        name: The name of the server to retrieve.
        registry_url: Base URL of the MCP Registry API (default: production).

    Returns:
        The server object with full details.
    """
    client = _get_client()
    try:
        url = _build_url(registry_url, f"/v1/servers/{name}")
        response = client.get(url)
        response.raise_for_status()
        return response.json()  # type: ignore[no-any-return]
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            return {"error": f"Server '{name}' not found"}
        return {
            "error": f"HTTP error: {e.response.status_code}",
            "detail": e.response.text,
        }
    except httpx.RequestError as e:
        return {"error": "Request failed", "detail": str(e)}
    finally:
        client.close()


@mcp.tool()
def get_server_versions(
    name: str,
    registry_url: str = DEFAULT_REGISTRY_URL,
) -> dict[str, Any]:
    """Get all available versions for a specific MCP server.

    Args:
        name: The name of the server.
        registry_url: Base URL of the MCP Registry API (default: production).

    Returns:
        A dict with available versions.
    """
    client = _get_client()
    try:
        url = _build_url(registry_url, f"/v1/servers/{name}/versions")
        response = client.get(url)
        response.raise_for_status()
        return response.json()  # type: ignore[no-any-return]
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            return {"error": f"Server '{name}' not found"}
        return {
            "error": f"HTTP error: {e.response.status_code}",
            "detail": e.response.text,
        }
    except httpx.RequestError as e:
        return {"error": "Request failed", "detail": str(e)}
    finally:
        client.close()


@mcp.resource("health://check")
def health_check() -> dict[str, Any]:
    """Check the health status of the MCP Registry API.

    Returns:
        A dict with health status information.
    """
    registry_url = DEFAULT_REGISTRY_URL
    client = _get_client()
    try:
        url = _build_url(registry_url, "/health")
        response = client.get(url)
        response.raise_for_status()
        return {"status": "healthy", "registry_url": registry_url}
    except httpx.RequestError:
        return {"status": "unhealthy", "registry_url": registry_url}
    finally:
        client.close()
