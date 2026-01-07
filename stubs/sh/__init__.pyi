"""Type stubs for sh library."""

from typing import Any

class ErrorReturnCode(Exception):
    """Exception raised when command returns non-zero exit code."""

    stderr: bytes
    stdout: bytes
    exit_code: int

class CommandNotFound(Exception):
    """Exception raised when command is not found."""

    pass

class RunningCommand:
    """Represents a running command."""
    def __str__(self) -> str: ...
    def __bytes__(self) -> bytes: ...

class Command:
    """Represents a shell command."""
    def __call__(self, *args: str, **kwargs: Any) -> RunningCommand: ...
    def __str__(self) -> str: ...

# Shell commands
fish: Command
bash: Command
zsh: Command

def __getattr__(name: str) -> Command: ...
