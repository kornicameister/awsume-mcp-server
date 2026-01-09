"""Shell detection and command initialization for awsume MCP server."""

from typing import Literal

import sh

Shell = Literal["fish", "bash", "zsh"]


def _detect_shell() -> Shell | None:
    """Detect which shell has awsume properly configured.

    Returns:
        Shell name (fish, bash, zsh) or None if none work properly.
    """
    shells_to_try: list[Shell] = ["fish", "bash", "zsh"]

    for shell_name in shells_to_try:
        try:
            shell_cmd = getattr(sh, shell_name, None)
            if shell_cmd is None:
                continue

            result = shell_cmd("-c", "awsume --list-profiles")
            output = str(result)

            error_indicators = [
                "not being sourced",
                "can only `return' from a function or sourced script",
                "command not found",
                "No such file or directory",
            ]

            if not any(indicator in output for indicator in error_indicators):
                return shell_name

        except (sh.ErrorReturnCode, sh.CommandNotFound, AttributeError):
            continue

    return None


def _get_shell_command(shell: Shell) -> sh.Command:
    """Get shell command object from sh library.

    Args:
        shell_name: Name of the shell (fish, bash, zsh)

    Returns:
        Shell command object from sh library

    Raises:
        RuntimeError: If shell is not available
    """
    shell_cmd = getattr(sh, shell, None)
    if shell_cmd is None:
        raise RuntimeError(f"Shell '{shell}' not available")
    return shell_cmd


_shell: Shell | None = None


def get_shell() -> sh.Command:
    global _shell
    """Detect and initialize the appropriate shell command for awsume.

    Returns:
        Shell command object configured for awsume

    Raises:
        RuntimeError: If no properly configured shell is found
    """
    if _shell is None:
        _shell = _detect_shell()
        if _shell is None:
            raise RuntimeError(
                "No properly configured shell found for awsume. "
                "Please ensure awsume is properly installed and configured "
                "in fish, bash, or zsh."
            )
        else:
            print(f"Using shell: {_shell}")

    return _get_shell_command(_shell)
