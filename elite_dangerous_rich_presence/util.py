import asyncio
import calendar
import re
import time
from enum import Enum, auto, unique
from functools import wraps
from pathlib import Path

import httpx
from loguru import logger

from elite_dangerous_rich_presence import API_LATEST_RELEASE_URL, __version__


_VERSION_PATTERN = re.compile(r"^[vV]?(\\d+)\\.(\\d+)(?:\\.(\\d+))?$")


def parse_release_version(value: str) -> tuple[int, int, int]:
    """Parse release tags such as v5.13 or v5.13.0 into comparable versions."""
    match = _VERSION_PATTERN.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Unsupported release version: {value!r}")
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch or 0)


def is_version_current(current_version: str, latest_release: str) -> bool:
    """Return True when the installed version is at least the latest release."""
    return parse_release_version(current_version) >= parse_release_version(latest_release)


@unique
class LaunchMode(Enum):
    STEAM = auto()
    EPIC = auto()
    EXECUTABLE = auto()


@unique
class UiMessages(Enum):
    RESTORE = auto()
    EXIT = auto()


def cancelable(func):
    @wraps(func)
    async def cancelled_task(*args, **kwargs):
        try:
            await func(*args, **kwargs)
        except asyncio.CancelledError:
            logger.debug("Cancelled {func}", func=func)
            return

    return cancelled_task


def now_as_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def iso_to_unix(timestamp: str) -> int:
    return calendar.timegm(time.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ"))


def remove_old_logs(files: list[str]):
    files.sort(reverse=True)
    for entry in files[3:]:
        Path(entry).unlink()


def is_latest_version() -> bool:
    """Return True when this installation is at least as new as the latest release."""
    try:
        response = httpx.get(
            API_LATEST_RELEASE_URL,
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=10.0,
        )
        response.raise_for_status()
        tag_name = response.json().get("tag_name")
        if not isinstance(tag_name, str):
            raise ValueError("GitHub did not return a release tag.")

        current = parse_release_version(__version__)
        latest = parse_release_version(tag_name)
        logger.debug(
            "Checking version, current: {current}, latest: {latest}",
            current=current,
            latest=latest,
        )
        return current >= latest
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        logger.warning("Unable to check the latest release: {error}", error=exc)
        # Avoid showing an incorrect update notification when GitHub is unavailable.
        return True
