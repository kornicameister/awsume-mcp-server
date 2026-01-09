"""Type definitions for awsume MCP server."""

from typing import Literal

from pydantic import BaseModel

ProfileType = Literal["user", "role"]
SortBy = Literal["name", "type", "account_id", "region", "mfa_required"]


class ProfileInfo(BaseModel):
    """AWS profile information."""

    name: str
    type: ProfileType
    source_profile: str | None = None
    mfa_required: bool
    region: str | None = None
    partition: str | None = None
    account_id: str | None = None


class PaginatedProfilesResponse(BaseModel):
    """Paginated response for profiles."""

    profiles: list[ProfileInfo]
    next_cursor: str | None = None


class PaginatedAccountsResponse(BaseModel):
    """Paginated response for accounts."""

    accounts: list[AccountInfo]
    next_cursor: str | None = None


class CredentialsInfo(BaseModel):
    """AWS credentials information."""

    access_key_id: str
    secret_access_key: str
    session_token: str
    expiry_time: str | None = None


class AssumeRoleResponse(BaseModel):
    """Response from assume_role operation."""

    profile_name: str
    credentials: CredentialsInfo | None = None
    status: str | None = None
    region: str


class AccountProfile(BaseModel):
    """Profile information within an account."""

    name: str
    type: ProfileType
    mfa_required: bool


class AccountInfo(BaseModel):
    """AWS account information."""

    account_id: str
    profiles: list[AccountProfile]
