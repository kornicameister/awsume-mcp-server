"""Core account management functions."""

import base64
import json

from ..profiles import get_profiles
from ..types import AccountInfo, AccountProfile, PaginatedAccountsResponse


async def get_accounts() -> list[AccountInfo]:
    """Get AWS accounts accessible through current profiles."""
    try:
        profiles = await get_profiles()
        accounts: dict[str, AccountInfo] = {}

        for profile in profiles:
            account_id = profile.account_id
            if account_id and account_id != "Unavailable":
                if account_id not in accounts:
                    accounts[account_id] = AccountInfo(
                        account_id=account_id, profiles=[]
                    )

                account_profile = AccountProfile(
                    name=profile.name,
                    type=profile.type,
                    mfa_required=profile.mfa_required,
                )
                accounts[account_id].profiles.append(account_profile)

        return sorted(accounts.values(), key=lambda a: a.account_id)

    except Exception as e:
        raise RuntimeError(f"Failed to list accounts: {str(e)}") from e


async def get_accounts_paginated(
    *,
    page_size: int = 50,
    cursor: str | None = None,
) -> PaginatedAccountsResponse:
    """Get paginated AWS accounts accessible through current profiles."""
    try:
        all_accounts = await get_accounts()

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
        page_accounts = all_accounts[start_index:end_index]

        # Create next cursor if more results exist
        next_cursor = None
        if end_index < len(all_accounts):
            cursor_data = {"start": end_index}
            next_cursor = base64.b64encode(json.dumps(cursor_data).encode()).decode()

        return PaginatedAccountsResponse(
            accounts=page_accounts, next_cursor=next_cursor
        )

    except Exception as e:
        raise RuntimeError(f"Failed to list accounts: {str(e)}") from e
