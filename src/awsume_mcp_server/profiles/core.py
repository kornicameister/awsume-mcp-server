"""Core profile management functions."""

import base64
import json
import re

from ..shell import get_shell
from ..types import PaginatedProfilesResponse, ProfileInfo, ProfileType, SortBy

shell = get_shell()
ansi_escape = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")


def _parse_awsume_profiles(output: str) -> list[ProfileInfo]:
    """Parse awsume --list-profiles table output into structured data."""
    profiles: list[ProfileInfo] = []
    output = ansi_escape.sub("", output.strip())
    if not output:
        return profiles

    lines = output.split("\n")

    # Find the header line and data lines
    in_table = False
    for line in lines:
        line = line.strip()
        if "PROFILE" in line and "TYPE" in line:
            in_table = True
            continue
        if not in_table or not line:
            continue

        # Parse table row using regex to handle spaces in names
        match = re.match(
            r"^(\S+(?:\s+\S+)*?)\s+(Role|User)\s+(\S+)\s+(Yes|No)\s+(\S+)\s+(\S+)\s+(\S+)",
            line,
        )
        if match:
            name, profile_type, source, mfa, region, partition, account = match.groups()

            profile_info = ProfileInfo(
                name=name.strip(),
                type=profile_type.lower(),
                source_profile=source if source != "None" else None,
                mfa_required=mfa == "Yes",
                region=region if region != "None" else None,
                partition=partition if partition != "?" else None,
                account_id=account if account != "Unavailable" else None,
            )
            profiles.append(profile_info)

    source_profiles_with_mfa = {
        p.name for p in profiles if p.mfa_required and p.type == "user"
    }
    for profile in profiles:
        if profile.source_profile in source_profiles_with_mfa:
            profile.mfa_required = True

    return profiles


async def get_profiles(
    *, profile_type: ProfileType | None = None, sort_by: SortBy = "name"
) -> list[ProfileInfo]:
    """Get all available AWS profiles from awsume configuration."""
    try:
        result = shell("-c", "awsume --list-profiles")
        profiles = _parse_awsume_profiles(str(result))

        if profile_type:
            profiles = [p for p in profiles if p.type == profile_type]

        # Sort profiles by specified attribute for deterministic output
        profiles.sort(key=lambda p: getattr(p, sort_by) or "")

        return profiles
    except Exception as e:
        raise RuntimeError(f"Failed to list profiles: {str(e)}") from e


async def get_profiles_paginated(
    *,
    page_size: int = 50,
    sort_by: SortBy = "name",
    cursor: str | None = None,
    profile_type: ProfileType | None = None,
) -> PaginatedProfilesResponse:
    """Get paginated AWS profiles from awsume configuration."""
    try:
        # Get all profiles first
        all_profiles = await get_profiles(profile_type=profile_type, sort_by=sort_by)

        # Parse cursor to get start index
        start_index = 0
        if cursor:
            try:
                cursor_data = json.loads(base64.b64decode(cursor).decode())
                start_index = cursor_data.get("start", 0)
            except Exception as e:
                raise RuntimeError("Invalid cursor") from e

        # Get page slice
        end_index = start_index + page_size
        page_profiles = all_profiles[start_index:end_index]

        # Create next cursor if more results exist
        next_cursor = None
        if end_index < len(all_profiles):
            cursor_data = {"start": end_index}
            next_cursor = base64.b64encode(json.dumps(cursor_data).encode()).decode()

        return PaginatedProfilesResponse(
            profiles=page_profiles, next_cursor=next_cursor
        )

    except Exception as e:
        raise RuntimeError(f"Failed to list profiles: {str(e)}") from e
