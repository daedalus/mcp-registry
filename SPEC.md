# SPEC.md — mcp-registry

## Purpose

A Model Context Protocol (MCP) server that provides tools to interact with the MCP Registry API. This server allows clients to discover, search, and retrieve information about available MCP servers from the official registry.

## Scope

- **In Scope:**
  - List all MCP servers from the registry with pagination support
  - Search servers by keyword/name
  - Get detailed information about a specific server by name
  - Retrieve server versions
  - Health check endpoints
  - Configurable registry URL (production, staging, local)

- **Not in Scope:**
  - Publishing servers to the registry (read-only)
  - Authentication/authorization handling
  - Caching layer

## Public API / Interface

### Tools

#### `list_mcp_servers`

Lists MCP servers from the MCP Registry with optional pagination and filtering.

```python
def list_mcp_servers(
    limit: int = 50,
    cursor: str | None = None,
    registry_url: str = "https://registry.modelcontextprotocol.io"
) -> dict
```

- **limit**: Maximum number of servers to return (1-100, default: 50)
- **cursor**: Pagination cursor for retrieving next set of results
- **registry_url**: Base URL of the MCP Registry API

Returns a dict with:
- `servers`: List of server objects
- `next_cursor`: Cursor for next page (or null if no more pages)

#### `search_mcp_servers`

Searches for MCP servers by name or keywords.

```python
def search_mcp_servers(
    query: str,
    limit: int = 50,
    registry_url: str = "https://registry.modelcontextprotocol.io"
) -> dict
```

- **query**: Search query string
- **limit**: Maximum number of results (1-100, default: 50)
- **registry_url**: Base URL of the MCP Registry API

Returns a dict with matching servers.

#### `get_mcp_server`

Gets detailed information about a specific MCP server by name.

```python
def get_mcp_server(
    name: str,
    registry_url: str = "https://registry.modelcontextprotocol.io"
) -> dict
```

- **name**: The name of the server to retrieve
- **registry_url**: Base URL of the MCP Registry API

Returns the server object with full details.

#### `get_server_versions`

Gets all available versions for a specific MCP server.

```python
def get_server_versions(
    name: str,
    registry_url: str = "https://registry.modelcontextprotocol.io"
) -> dict
```

- **name**: The name of the server
- **registry_url**: Base URL of the MCP Registry API

Returns a dict with available versions.

### Resources

#### `health://check`

Returns the health status of the MCP Registry API.

```python
def health_check(registry_url: str = "https://registry.modelcontextprotocol.io") -> dict
```

## Data Formats

### Server Object Structure

```json
{
  "name": "string",
  "displayName": "string",
  "description": "string",
  "author": "string",
  "repository": {
    "url": "string",
    "source": "github"
  },
  "version": "string",
  "packages": [
    {
      "registryType": "pypi|npm|docker",
      "identifier": "string",
      "version": "string",
      "transport": {
        "type": "stdio|http|sse"
      }
    }
  ],
  "keywords": ["string"]
}
```

## Edge Cases

1. **Empty results**: Return empty list when no servers match query
2. **Invalid cursor**: Handle invalid/expired pagination cursors gracefully
3. **Network errors**: Handle connection timeouts and return meaningful error messages
4. **Server not found**: Return clear error when requested server doesn't exist
5. **Rate limiting**: Handle 429 responses appropriately
6. **Invalid limit**: Clamp limit to valid range (1-100)
7. **Empty query**: Return all servers (up to limit) when query is empty

## Performance & Constraints

- Default timeout: 30 seconds for API requests
- Maximum servers per request: 100
- Minimum servers per request: 1
- No caching required (fetch fresh data each time)
