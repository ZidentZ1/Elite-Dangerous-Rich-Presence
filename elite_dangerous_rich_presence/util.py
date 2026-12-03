import asyncio
import calendar
import time
from enum import Enum, auto, unique
from functools import wraps
from pathlib import Path

import httpx
from loguru import logger

from elite_dangerous_rich_presence import API_LATEST_RELEASE_URL, __version__
from elite_dangerous_rich_presence.updater import parse_version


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
    """Return True when this build is at least as new as the latest GitHub release."""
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

        latest_version = parse_version(tag_name)
        current_version = parse_version(__version__)
        logger.debug(
            "Checking version, current: {current}, latest: {latest}",
            current=current_version,
            latest=latest_version,
        )
        return current_version >= latest_version
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        logger.warning("Unable to check the latest release: {error}", error=exc)
        # Avoid showing an incorrect update notification when GitHub is unavailable.
        return True
