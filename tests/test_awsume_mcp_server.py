"""Tests for awsume MCP server tools."""

from unittest.mock import patch

import pytest
from fastmcp import Client

from awsume_mcp_server import mcp


async def test_list_profiles_returns_paginated_profiles() -> None:
    """Test that list_profiles returns properly paginated profile data."""
    mock_shell_output = """
PROFILE                TYPE    SOURCE    MFA    REGION        PARTITION    ACCOUNT
test-role              Role    default   No     us-east-1     aws          123456789012
test-user              User    None      Yes    us-west-2     aws          987654321098
"""

    with patch("awsume_mcp_server.profiles.core.shell") as mock_shell:
        mock_shell.return_value = mock_shell_output

        async with Client(mcp) as client:
            result = await client.call_tool("list_profiles", {"page_size": 10})

            response = result.data
            assert hasattr(response, "profiles")
            assert hasattr(response, "nextCursor")
            assert len(response.profiles) == 2
            assert response.profiles[0].name == "test-role"
            assert response.profiles[0].type == "role"
            assert response.profiles[1].name == "test-user"
            assert response.profiles[1].type == "user"


async def test_list_accounts_returns_paginated_accounts() -> None:
    """Test that list_accounts returns properly paginated account data."""
    mock_shell_output = """
PROFILE                TYPE    SOURCE    MFA    REGION        PARTITION    ACCOUNT
test-role              Role    default   No     us-east-1     aws          123456789012
test-user              User    None      Yes    us-west-2     aws          987654321098
"""

    with patch("awsume_mcp_server.profiles.core.shell") as mock_shell:
        mock_shell.return_value = mock_shell_output

        async with Client(mcp) as client:
            result = await client.call_tool("list_accounts", {"page_size": 10})

            response = result.data
            assert hasattr(response, "accounts")
            assert hasattr(response, "nextCursor")
            assert len(response.accounts) == 2


async def test_assume_role_with_mfa_token() -> None:
    """Test that assume_role passes MFA token correctly."""
    with patch("awsume_mcp_server.auth.core.shell") as mock_shell:
        mock_shell.return_value = (
            '{"AccessKeyId": "AKIA123", "SecretAccessKey": "secret", '
            '"SessionToken": "token"}'
        )

        async with Client(mcp) as client:
            result = await client.call_tool(
                "assume_role", {"profile_name": "test-profile", "mfa_token": "123456"}
            )

            response = result.data
            assert response.profile_name == "test-profile"
            assert hasattr(response, "credentials")


async def test_assume_role_error_handling() -> None:
    """Test that assume_role handles errors gracefully."""
    with patch(
        "awsume_mcp_server.auth.core.shell", side_effect=Exception("Assume error")
    ):
        async with Client(mcp) as client:
            with pytest.raises(Exception) as exc_info:
                await client.call_tool(
                    "assume_role", {"profile_name": "invalid-profile"}
                )

            assert "Failed to assume role 'invalid-profile'" in str(exc_info.value)
