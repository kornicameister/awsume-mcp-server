"""Core authentication and role assumption functions."""

import re

from fastmcp import Context

from ..shell import get_shell
from ..types import AssumeRoleResponse, CredentialsInfo

shell = get_shell()


async def assume_aws_role(
    *,
    ctx: Context,
    profile_name: str,
    mfa_token: str | None = None,
    role_duration: int | None = None,
    region: str | None = None,
) -> AssumeRoleResponse:
    """Assume an AWS role using awsume and return session information."""
    cmd_parts = ["awsume", profile_name]

    if mfa_token:
        cmd_parts.extend(["--mfa-token", mfa_token])
    if role_duration:
        cmd_parts.extend(["--role-duration", str(role_duration)])
    if region:
        cmd_parts.extend(["--region", region])

    cmd = " ".join(cmd_parts) + " && env | grep AWS_"

    try:
        result = shell("-c", cmd)
        
        env_output = str(result).strip()
        env_output = re.sub(r'\x1b\[[0-9;]*[mK]', '', env_output)

        if env_output:
            creds = {}
            for line in env_output.split("\n"):
                if "=" in line:
                    key, value = line.split("=", 1)
                    creds[key] = value

            access_key = creds.get("AWS_ACCESS_KEY_ID")
            secret_key = creds.get("AWS_SECRET_ACCESS_KEY")
            session_token = creds.get("AWS_SESSION_TOKEN")

            if access_key and secret_key:
                credentials = CredentialsInfo(
                    access_key_id=access_key,
                    secret_access_key=secret_key,
                    session_token=session_token,
                    expiry_time=None,
                )

                return AssumeRoleResponse(
                    profile_name=profile_name,
                    credentials=credentials,
                    region=region or "us-east-1",
                )

        return AssumeRoleResponse(
            profile_name=profile_name, status="assumed", region=region or "us-east-1"
        )

    except Exception as e:
        error_msg = str(e)

        if (
            "mfa" in error_msg.lower()
            or "token" in error_msg.lower()
            or "authentication" in error_msg.lower()
        ):
            mfa_result = await ctx.elicit(
                f"MFA token required for profile '{profile_name}':", response_type=str
            )

            if mfa_result.action == "accept" and mfa_result.data:
                return await assume_aws_role(
                    ctx=ctx,
                    profile_name=profile_name,
                    mfa_token=str(mfa_result.data),
                    role_duration=role_duration,
                    region=region,
                )
            else:
                raise RuntimeError("MFA token required but not provided") from e

        raise RuntimeError(
            f"Failed to assume role '{profile_name}': {error_msg}"
        ) from e
