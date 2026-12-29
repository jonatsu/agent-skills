"""The two ways a command can fail, each with its own exit code."""


class UsageError(Exception):
    """The invocation or its input files are wrong (exit 2)."""


class RunError(Exception):
    """The invocation is fine, but the runs could not be done (exit 1)."""
