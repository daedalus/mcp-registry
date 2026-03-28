from unittest.mock import MagicMock

from httpx import HTTPStatusError, RequestError

from mcp_registry._server import (
    MAX_LIMIT,
    MIN_LIMIT,
    _clamp_limit,
    get_mcp_server,
    get_server_versions,
    health_check,
    list_mcp_servers,
    search_mcp_servers,
)


class TestClampLimit:
    def test_within_bounds(self):
        assert _clamp_limit(50) == 50

    def test_above_max(self):
        assert _clamp_limit(200) == MAX_LIMIT

    def test_below_min(self):
        assert _clamp_limit(0) == MIN_LIMIT

    def test_negative(self):
        assert _clamp_limit(-5) == MIN_LIMIT

    def test_exact_max(self):
        assert _clamp_limit(MAX_LIMIT) == MAX_LIMIT

    def test_exact_min(self):
        assert _clamp_limit(MIN_LIMIT) == MIN_LIMIT


class TestListMcpServers:
    def test_successful_list(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "servers": sample_servers,
            "nextCursor": "next-page-token",
        }
        mock_httpx_client.get.return_value = mock_response

        result = list_mcp_servers(limit=50, registry_url="https://registry.example.com")

        assert "servers" in result
        assert result["servers"] == sample_servers
        assert result["next_cursor"] == "next-page-token"
        mock_httpx_client.get.assert_called_once()

    def test_with_cursor(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "servers": sample_servers,
            "nextCursor": None,
        }
        mock_httpx_client.get.return_value = mock_response

        list_mcp_servers(limit=25, cursor="test-cursor")

        mock_httpx_client.get.assert_called_once()
        call_args = mock_httpx_client.get.call_args
        assert call_args.kwargs["params"]["limit"] == 25
        assert call_args.kwargs["params"]["cursor"] == "test-cursor"

    def test_http_error(self, mock_httpx_client):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        error = HTTPStatusError("Error", request=MagicMock(), response=mock_response)
        mock_httpx_client.get.side_effect = error

        result = list_mcp_servers()

        assert "error" in result
        assert result["error"] == "HTTP error: 500"

    def test_limit_clamping(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {"servers": sample_servers}
        mock_httpx_client.get.return_value = mock_response

        list_mcp_servers(limit=150)

        call_args = mock_httpx_client.get.call_args
        assert call_args.kwargs["params"]["limit"] == MAX_LIMIT


class TestSearchMcpServers:
    def test_search_by_name(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {"servers": sample_servers}
        mock_httpx_client.get.return_value = mock_response

        result = search_mcp_servers(
            query="test", registry_url="https://registry.example.com"
        )

        assert result["count"] == 1
        assert result["servers"][0]["name"] == "test-server"

    def test_search_empty_query(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {"servers": sample_servers}
        mock_httpx_client.get.return_value = mock_response

        result = search_mcp_servers(query="")

        assert result["count"] == 2

    def test_search_no_matches(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {"servers": sample_servers}
        mock_httpx_client.get.return_value = mock_response

        result = search_mcp_servers(query="nonexistent")

        assert result["count"] == 0

    def test_search_by_keyword(self, mock_httpx_client, sample_servers):
        mock_response = MagicMock()
        mock_response.json.return_value = {"servers": sample_servers}
        mock_httpx_client.get.return_value = mock_response

        result = search_mcp_servers(query="productivity")

        assert result["count"] == 1
        assert result["servers"][0]["name"] == "another-server"


class TestGetMcpServer:
    def test_successful_get(self, mock_httpx_client, sample_server_detail):
        mock_response = MagicMock()
        mock_response.json.return_value = sample_server_detail
        mock_httpx_client.get.return_value = mock_response

        result = get_mcp_server("test-server")

        assert result["name"] == "test-server"
        mock_httpx_client.get.assert_called_once()

    def test_not_found(self, mock_httpx_client):
        mock_response = MagicMock()
        mock_response.status_code = 404
        error = HTTPStatusError(
            "Not Found", request=MagicMock(), response=mock_response
        )
        mock_httpx_client.get.side_effect = error

        result = get_mcp_server("nonexistent")

        assert "error" in result
        assert "not found" in result["error"].lower()


class TestGetServerVersions:
    def test_successful_get(self, mock_httpx_client, sample_versions):
        mock_response = MagicMock()
        mock_response.json.return_value = sample_versions
        mock_httpx_client.get.return_value = mock_response

        result = get_server_versions("test-server")

        assert result["versions"] == ["1.0.0", "0.9.0", "0.8.0"]

    def test_not_found(self, mock_httpx_client):
        mock_response = MagicMock()
        mock_response.status_code = 404
        error = HTTPStatusError(
            "Not Found", request=MagicMock(), response=mock_response
        )
        mock_httpx_client.get.side_effect = error

        result = get_server_versions("nonexistent")

        assert "error" in result


class TestHealthCheck:
    def test_healthy(self, mock_httpx_client):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_httpx_client.get.return_value = mock_response

        result = health_check()

        assert result["status"] == "healthy"

    def test_unhealthy(self, mock_httpx_client):
        mock_httpx_client.get.side_effect = RequestError("Connection failed")

        result = health_check()

        assert result["status"] == "unhealthy"
