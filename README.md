# AWSume MCP Server

FastMCP server wrapping [awsume](https://github.com/trek10inc/awsume) Python functionality for AWS credential management.

## Features

- **list_profiles**: List all available AWS profiles from awsume configuration
- **list_accounts**: List AWS accounts accessible through current profiles
- **assume_role**: Assume an AWS role using awsume and return session information

## Requirements

- Python >= 3.14
- awsume configured with AWS profiles
- uvx for running

## Installation & Usage

### Run with uvx (recommended)

```bash
# Run directly with uvx
uvx --from git+https://github.com/kornicameister/awsume-mcp-server awsume-mcp-server

# Or install and run
uvx install git+https://github.com/kornicameister/awsume-mcp-server
uvx awsume-mcp-server
```

### Development

```bash
# Clone and setup
git clone https://github.com/kornicameister/awsume-mcp-server.git
cd awsume-mcp-server
uv sync --group dev

# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov

# Format and lint
uv run ruff format
uv run ruff check
uv run mypy src

# Run server locally
uv run python -m awsume_mcp_server
```

## MCP Tools

### list_profiles

Lists all AWS profiles configured in awsume.

**Returns:**

```json
[
  {
    "name": "my-role",
    "type": "role",
    "role_arn": "arn:aws:iam::123456789012:role/MyRole",
    "source_profile": "default",
    "region": "us-east-1"
  },
  {
    "name": "my-user",
    "type": "user",
    "region": "us-west-2",
    "mfa_serial": "arn:aws:iam::123456789012:mfa/user"
  }
]
```

### list_accounts

Lists AWS accounts accessible through configured profiles.

**Returns:**

```json
[
  {
    "account_id": "123456789012",
    "profiles": [
      {
        "name": "my-role",
        "type": "role",
        "arn": "arn:aws:iam::123456789012:role/MyRole"
      }
    ]
  }
]
```

### assume_role

Assumes an AWS role and returns session information.

**Parameters:**

- `profile_name` (required): Name of the AWS profile to assume
- `mfa_token` (optional): MFA token if required
- `role_duration` (optional): Duration in seconds for the assumed role session
- `region` (optional): AWS region to use

**Returns:**

```json
{
  "profile_name": "my-role",
  "account_id": "123456789012",
  "user_id": "AIDACKCEVSQ6C2EXAMPLE",
  "arn": "arn:aws:iam::123456789012:role/MyRole",
  "region": "us-east-1",
  "credentials": {
    "access_key_id": "AKIAIOSFODNN7EXAMPLE",
    "secret_access_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    "session_token": "session-token",
    "expiry_time": "2024-01-01T12:00:00"
  }
}
```

## Configuration

The server uses your existing awsume configuration from `~/.aws/config` and `~/.aws/credentials`.

Make sure awsume is properly configured:

```bash
# Install awsume if not already installed
pip install awsume

# Configure your AWS profiles
awsume-configure
```

## License

MIT
