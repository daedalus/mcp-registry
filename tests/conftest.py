from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def mock_httpx_client():
    with patch("mcp_registry._server.httpx.Client") as mock_client:
        mock_instance = MagicMock()
        mock_client.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def sample_servers():
    return [
        {
            "name": "test-server",
            "displayName": "Test Server",
            "description": "A test MCP server",
            "author": "test-author",
            "repository": {
                "url": "https://github.com/test/test-server",
                "source": "github",
            },
            "version": "1.0.0",
            "packages": [
                {
                    "registryType": "pypi",
                    "identifier": "test-server",
                    "version": "1.0.0",
                    "transport": {"type": "stdio"},
                }
            ],
            "keywords": ["test", "example"],
        },
        {
            "name": "another-server",
            "displayName": "Another Server",
            "description": "Another MCP server",
            "author": "other-author",
            "repository": {
                "url": "https://github.com/other/another-server",
                "source": "github",
            },
            "version": "2.0.0",
            "packages": [
                {
                    "registryType": "npm",
                    "identifier": "another-server",
                    "version": "2.0.0",
                    "transport": {"type": "stdio"},
                }
            ],
            "keywords": ["productivity"],
        },
    ]


@pytest.fixture
def sample_server_detail():
    return {
        "name": "test-server",
        "displayName": "Test Server",
        "description": "A test MCP server for unit testing",
        "author": "test-author",
        "repository": {
            "url": "https://github.com/test/test-server",
            "source": "github",
        },
        "version": "1.0.0",
        "packages": [
            {
                "registryType": "pypi",
                "identifier": "test-server",
                "version": "1.0.0",
                "transport": {"type": "stdio"},
            }
        ],
        "keywords": ["test", "example", "testing"],
    }


@pytest.fixture
def sample_versions():
    return {
        "name": "test-server",
        "versions": ["1.0.0", "0.9.0", "0.8.0"],
    }
