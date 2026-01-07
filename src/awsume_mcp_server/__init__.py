"""FastMCP server wrapping awsume CLI functionality for AWS credential management."""

from typing import Optional

from fastmcp import Context, FastMCP

from .tools import assume_aws_role, get_accounts_paginated, get_profiles_paginated
from .types import (
    AssumeRoleResponse,
    PaginatedAccountsResponse,
    PaginatedProfilesResponse,
    ProfileType,
    SortBy,
)

# Initialize the FastMCP server
mcp = FastMCP("AWSume MCP Server")


@mcp.tool
async def list_profiles(
    ctx: Context,
    page_size: int = 50,
    sort_by: SortBy = "name",
    cursor: str | None = None,
    profile_type: ProfileType | None = None,
) -> PaginatedProfilesResponse:
    """List AWS profiles with pagination and sorting support.

    Args:
        ctx: FastMCP context
        page_size: Number of profiles per page (default: 50)
        cursor: Pagination cursor for next page
        profile_type: Filter by profile type ('user' or 'role'). If None, returns all profiles.
        sort_by: Sort profiles by attribute: 'name', 'type', 'account_id', 'region', 'mfa_required' (default: 'name')

    Returns:
        Paginated response with profiles and next cursor

    Raises:
        RuntimeError: If unable to list profiles
    """
    return await get_profiles_paginated(
        profile_type=profile_type, page_size=page_size, cursor=cursor, sort_by=sort_by
    )


@mcp.tool
async def list_accounts(
    ctx: Context,
    page_size: int = 50,
    cursor: str | None = None,
) -> PaginatedAccountsResponse:
    """List AWS accounts accessible through current profiles.

    Args:
        ctx: FastMCP context
        page_size: Number of profiles per page (default: 50)
        cursor: Pagination cursor for next page

    Returns:
        List of AWS account information with associated profiles

    Raises:
        RuntimeError: If unable to list accounts
    """
    return await get_accounts_paginated(page_size=page_size, cursor=cursor)


@mcp.tool
async def assume_role(
    ctx: Context,
    profile_name: str,
    mfa_token: str | None = None,
    role_duration: int | None = None,
    region: str | None = None,
) -> AssumeRoleResponse:
    """Assume an AWS role using awsume and return session information.

    Args:
        ctx: FastMCP context
        profile_name: Name of the AWS profile to assume
        mfa_token: MFA token if required
        role_duration: Duration in seconds for the assumed role session
        region: AWS region to use

    Returns:
        Dictionary containing session information and credentials

    Raises:
        RuntimeError: If unable to assume role
    """
    return await assume_aws_role(
        ctx=ctx,
        profile_name=profile_name,
        mfa_token=mfa_token,
        role_duration=role_duration,
        region=region,
    )


def main() -> None:
    """Main entry point for the awsume MCP server."""
    mcp.run(show_banner=False)


if __name__ == "__main__":
    main()
