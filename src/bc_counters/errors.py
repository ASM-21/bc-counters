"""Errors that the CLI turns into plain messages and exit codes (docs/SPEC.md section 4).

Every message says what happened, why, and what to do next.
"""

from __future__ import annotations


class BcCountersError(Exception):
    """Base class for expected errors. The CLI prints the message, never a stack trace."""

    exit_code = 1


class InputError(BcCountersError):
    """A file the user gave is not usable (for example an owned.json that breaks the schema)."""

    exit_code = 3


class DatasetError(BcCountersError):
    """bc-dataset tables are missing, damaged, or in a format this version does not read."""

    exit_code = 3


def explain(what: str, why: str, todo: str) -> str:
    """One message in the house style: what happened, why, what to do."""
    return f"{what}. Why: {why}. What to do: {todo}"
