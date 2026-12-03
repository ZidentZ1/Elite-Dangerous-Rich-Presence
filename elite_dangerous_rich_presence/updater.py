"""Check, download, validate, and install official Windows releases in-app."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Awaitable, Callable

import httpx

from elite_dangerous_rich_presence import API_LATEST_RELEASE_URL, __version__

EXPECTED_EXECUTABLE = "Elite Dangerous Rich Presence.exe"
RELEASE_DOWNLOAD_PREFIX = (
    "https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/releases/download/"
)
MAX_UPDATE_BYTES = 500 * 1024 * 1024
_VERSION_PATTERN = re.compile(
    r"^[vV]?(\d+)\.(\d+)(?:\.(\d+))?(?:[-+][0-9A-Za-z.-]+)?$"
)

ProgressCallback = Callable[[int, int], Awaitable[None]]


@dataclass(frozen=True)
class ReleaseInfo:
    tag_name: str
    html_url: str
    asset_name: str
    download_url: str
    asset_size: int
    digest: str | None

    @property
    def is_newer(self) -> bool:
        return parse_version(self.tag_name) > parse_version(__version__)


def parse_version(value: str) -> tuple[int, int, int]:
    """Parse 5.12, v5.12.0, or v5.12.1-rc1 into a comparable version tuple."""
    match = _VERSION_PATTERN.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Unsupported version tag: {value!r}")
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch or 0)


def get_current_version() -> str:
    return ".".join(str(part) for part in parse_version(__version__))


async def fetch_latest_release() -> ReleaseInfo:
    """Fetch the latest published release and its Windows x64 package metadata."""
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        response = await client.get(API_LATEST_RELEASE_URL, headers=headers)
        response.raise_for_status()
        payload = response.json()

    tag_name = payload.get("tag_name")
    html_url = payload.get("html_url")
    if not isinstance(tag_name, str) or not isinstance(html_url, str):
        raise RuntimeError("GitHub returned release information in an unexpected format.")

    parse_version(tag_name)
    assets = payload.get("assets", [])
    asset = next(
        (
            item
            for item in assets
            if isinstance(item, dict)
            and str(item.get("name", "")).endswith("Windows-x64.zip")
        ),
        None,
    )
    if asset is None:
        raise RuntimeError(f"Release {tag_name} does not contain a Windows x64 ZIP package.")

    download_url = asset.get("browser_download_url")
    asset_name = asset.get("name")
    asset_size = int(asset.get("size") or 0)
    digest = asset.get("digest")
    if (
        not isinstance(download_url, str)
        or not download_url.startswith(RELEASE_DOWNLOAD_PREFIX)
        or not isinstance(asset_name, str)
        or asset_size <= 0
        or asset_size > MAX_UPDATE_BYTES
    ):
        raise RuntimeError("The Windows update package metadata failed validation.")

    return ReleaseInfo(
        tag_name=tag_name,
        html_url=html_url,
        asset_name=asset_name,
        download_url=download_url,
        asset_size=asset_size,
        digest=digest if isinstance(digest, str) else None,
    )


def _validate_archive(archive_path: Path, release: ReleaseInfo) -> None:
    if not zipfile.is_zipfile(archive_path):
        raise RuntimeError("The downloaded update is not a valid ZIP archive.")

    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        if EXPECTED_EXECUTABLE not in names:
            raise RuntimeError(
                f"The update package does not contain {EXPECTED_EXECUTABLE!r} at its root."
            )
        if not any(name.startswith("_internal/") for name in names):
            raise RuntimeError("The update package is missing its application dependencies.")

        for name in names:
            safe_name = name.replace("\\", "/")
            member = PurePosixPath(safe_name)
            if member.is_absolute() or ".." in member.parts:
                raise RuntimeError("The update package contains an unsafe file path.")
            if member.parts and ":" in member.parts[0]:
                raise RuntimeError("The update package contains an unsafe file path.")

        corrupt_member = archive.testzip()
        if corrupt_member is not None:
            raise RuntimeError(f"The update package is corrupt at {corrupt_member!r}.")

    if release.digest and release.digest.startswith("sha256:"):
        expected_hash = release.digest.partition(":")[2].lower()
        hasher = hashlib.sha256()
        with archive_path.open("rb") as package:
            for chunk in iter(lambda: package.read(1024 * 1024), b""):
                hasher.update(chunk)
        if hasher.hexdigest().lower() != expected_hash:
            raise RuntimeError("The downloaded update failed its SHA-256 checksum.")


async def download_update(
    release: ReleaseInfo,
    on_progress: ProgressCallback | None = None,
) -> Path:
    """Download the release ZIP to a temporary folder and validate it before install."""
    update_dir = Path(tempfile.gettempdir()) / "Elite-Dangerous-Rich-Presence-Updates"
    update_dir.mkdir(parents=True, exist_ok=True)
    archive_path = update_dir / release.asset_name
    if archive_path.exists():
        archive_path.unlink()

    headers = {
        "Accept": "application/octet-stream",
        "User-Agent": "Elite-Dangerous-Rich-Presence-Updater",
    }
    downloaded = 0
    last_reported = 0

    try:
        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
            async with client.stream("GET", release.download_url, headers=headers) as response:
                response.raise_for_status()
                header_size = int(response.headers.get("content-length") or release.asset_size)
                if header_size <= 0 or header_size > MAX_UPDATE_BYTES:
                    raise RuntimeError("The update package has an invalid download size.")

                with archive_path.open("wb") as output:
                    async for chunk in response.aiter_bytes(1024 * 1024):
                        downloaded += len(chunk)
                        if downloaded > MAX_UPDATE_BYTES or downloaded > release.asset_size:
                            raise RuntimeError("The update download exceeded its expected size.")
                        output.write(chunk)

                        if (
                            on_progress
                            and (
                                downloaded - last_reported >= 4 * 1024 * 1024
                                or downloaded == header_size
                            )
                        ):
                            await on_progress(downloaded, header_size)
                            last_reported = downloaded

        if downloaded != release.asset_size:
            raise RuntimeError(
                f"Incomplete update download. Expected {release.asset_size} bytes, "
                f"received {downloaded} bytes."
            )

        _validate_archive(archive_path, release)
        return archive_path
    except Exception:
        archive_path.unlink(missing_ok=True)
        raise


def _powershell_literal(value: str | Path) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def launch_update_installer(archive_path: Path) -> Path:
    """Start a detached PowerShell helper that waits for this app, installs, and restarts."""
    if os.name != "nt" or not getattr(sys, "frozen", False):
        raise RuntimeError(
            "Automatic installation is available only in the packaged Windows application."
        )

    executable = Path(sys.executable).resolve()
    if executable.name.lower() != EXPECTED_EXECUTABLE.lower():
        raise RuntimeError(
            "The running executable name does not match the official Windows package."
        )

    install_dir = executable.parent
    helper_path = archive_path.with_name("apply-edrp-update.ps1")
    process_id = os.getpid()

    script = f"""$ErrorActionPreference = 'Stop'
$processIdToWait = {process_id}
$archive = {_powershell_literal(archive_path)}
$target = {_powershell_literal(install_dir)}
$executable = {_powershell_literal(executable)}
try {{
    while (Get-Process -Id $processIdToWait -ErrorAction SilentlyContinue) {{
        Start-Sleep -Milliseconds 500
    }}

    # Merge release files into the app folder. User settings.json is not part
    # of the release ZIP, so the user's settings remain in place.
    Expand-Archive -LiteralPath $archive -DestinationPath $target -Force
    if (-not (Test-Path -LiteralPath $executable)) {{
        throw 'The application executable was not found after installing the update.'
    }}

    Start-Process -FilePath $executable -WorkingDirectory $target
    Remove-Item -LiteralPath $archive -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $PSCommandPath -Force -ErrorAction SilentlyContinue
}}
catch {{
    $message = 'The update could not be installed.' + [Environment]::NewLine + [Environment]::NewLine + $_.Exception.Message
    try {{
        Add-Type -AssemblyName System.Windows.Forms
        [System.Windows.Forms.MessageBox]::Show(
            $message,
            'Elite Dangerous Rich Presence Update',
            [System.Windows.Forms.MessageBoxButtons]::OK,
            [System.Windows.Forms.MessageBoxIcon]::Error
        ) | Out-Null
    }} catch {{
        Write-Error $message
    }}
}}
"""
    helper_path.write_text(script, encoding="utf-8-sig")

    creation_flags = (
        getattr(subprocess, "DETACHED_PROCESS", 0)
        | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    )
    try:
        subprocess.Popen(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-WindowStyle",
                "Hidden",
                "-File",
                str(helper_path),
            ],
            cwd=str(archive_path.parent),
            creationflags=creation_flags,
            close_fds=True,
        )
    except OSError:
        helper_path.unlink(missing_ok=True)
        raise

    return helper_path
