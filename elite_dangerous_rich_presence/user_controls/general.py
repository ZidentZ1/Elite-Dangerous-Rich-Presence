import sys
from typing import Any, Callable
from urllib.parse import urlsplit

import flet as ft
from flet_core.types import (
    AnimationValue,
    ClipBehavior,
    OffsetValue,
    ResponsiveNumber,
    RotateValue,
    ScaleValue,
)
from loguru import logger

from elite_dangerous_rich_presence.settings_config import (
    DEFAULT_JOURNAL_PATH,
    save_afterwards,
    settings,
)
from elite_dangerous_rich_presence.updater import (
    ReleaseInfo,
    download_update,
    fetch_latest_release,
    get_current_version,
    launch_update_installer,
)


class GeneralOptions(ft.UserControl):
    def __init__(
        self,
        controls: list[ft.Control] | None = None,
        ref: ft.Ref | None = None,
        width: ft.OptionalNumber = None,
        height: ft.OptionalNumber = None,
        left: ft.OptionalNumber = None,
        top: ft.OptionalNumber = None,
        right: ft.OptionalNumber = None,
        bottom: ft.OptionalNumber = None,
        expand: None | bool | int = None,
        col: ResponsiveNumber | None = None,
        opacity: ft.OptionalNumber = None,
        rotate: RotateValue = None,
        scale: ScaleValue = None,
        offset: OffsetValue = None,
        aspect_ratio: ft.OptionalNumber = None,
        animate_opacity: AnimationValue = None,
        animate_size: AnimationValue = None,
        animate_position: AnimationValue = None,
        animate_rotation: AnimationValue = None,
        animate_scale: AnimationValue = None,
        animate_offset: AnimationValue = None,
        on_animation_end=None,
        visible: bool | None = None,
        disabled: bool | None = None,
        data: Any = None,
        clip_behavior: ClipBehavior | None = None,
        on_update_started: Callable[[], None] | None = None,
    ):
        super().__init__(
            controls,
            ref,
            width,
            height,
            left,
            top,
            right,
            bottom,
            expand,
            col,
            opacity,
            rotate,
            scale,
            offset,
            aspect_ratio,
            animate_opacity,
            animate_size,
            animate_position,
            animate_rotation,
            animate_scale,
            animate_offset,
            on_animation_end,
            visible,
            disabled,
            data,
            clip_behavior,
        )

        self.on_update_started = on_update_started
        self.latest_release: ReleaseInfo | None = None
        self.journal_path = ft.TextField(
            label="Journal Path",
            value=settings.general.journal_path,
            on_blur=self.validate_journal_path,
            on_submit=self.validate_journal_path,
        )
        self.custom_button_label = ft.TextField(
            label="Discord Button Name",
            hint_text="e.g. View Inara Profile",
            value=settings.general.custom_button_label,
            max_length=32,
            on_blur=self.validate_custom_button_label,
            on_submit=self.validate_custom_button_label,
        )
        self.custom_button_url = ft.TextField(
            label="Discord Button Link",
            hint_text="e.g. https://inara.cz/elite/cmdr/123456/",
            value=settings.general.custom_button_url,
            max_length=512,
            on_blur=self.validate_custom_button_url,
            on_submit=self.validate_custom_button_url,
        )
        self.update_status = ft.Text(
            f"Installed version: {get_current_version()}",
            size=12,
        )
        self.check_updates_button = ft.ElevatedButton(
            text="Check for Updates",
            icon=ft.icons.REFRESH,
            on_click=self.check_for_updates,
        )
        self.install_update_button = ft.ElevatedButton(
            text="Update Now",
            icon=ft.icons.DOWNLOAD,
            on_click=self.install_update,
            visible=False,
            disabled=True,
        )

    async def check_for_updates(self, event: ft.ControlEvent):
        self.check_updates_button.disabled = True
        self.install_update_button.visible = False
        self.latest_release = None
        self.update_status.value = "Checking GitHub for the latest release..."
        await self.update_async()

        try:
            release = await fetch_latest_release()
            self.latest_release = release
            current = get_current_version()

            if release.is_newer:
                self.update_status.value = (
                    f"Version {release.tag_name} is available. "
                    f"You have {current}."
                )
                self.install_update_button.visible = True
                self.install_update_button.disabled = not (
                    self.on_update_started is not None
                    and getattr(sys, "frozen", False)
                )
                if self.install_update_button.disabled:
                    self.update_status.value += (
                        " Automatic installation is available in the packaged Windows app."
                    )
            else:
                self.update_status.value = (
                    f"You are up to date. Latest release: {release.tag_name}."
                )
        except Exception as exc:
            logger.exception("Manual update check failed")
            self.update_status.value = f"Unable to check for updates: {exc}"
        finally:
            self.check_updates_button.disabled = False
            await self.update_async()

    async def install_update(self, event: ft.ControlEvent):
        release = self.latest_release
        if release is None:
            self.update_status.value = "Check for updates before installing."
            await self.update_async()
            return

        self.check_updates_button.disabled = True
        self.install_update_button.disabled = True
        self.update_status.value = f"Preparing update {release.tag_name}..."
        await self.update_async()

        async def show_progress(downloaded: int, total: int):
            percent = min(100, int(downloaded * 100 / total)) if total else 0
            downloaded_mb = downloaded / (1024 * 1024)
            total_mb = total / (1024 * 1024)
            self.update_status.value = (
                f"Downloading {release.tag_name}: {percent}% "
                f"({downloaded_mb:.1f} / {total_mb:.1f} MB)"
            )
            await self.update_async()

        try:
            archive_path = await download_update(release, show_progress)
            self.update_status.value = "Download verified. Preparing application restart..."
            await self.update_async()

            if self.on_update_started is None:
                raise RuntimeError("The application shutdown callback is not available.")

            launch_update_installer(archive_path)
            self.update_status.value = "Update is ready. Closing and restarting the application..."
            await self.update_async()
            self.on_update_started()
        except Exception as exc:
            logger.exception("In-app update failed")
            self.update_status.value = f"Update failed: {exc}"
            self.check_updates_button.disabled = False
            self.install_update_button.disabled = False
            await self.update_async()

    @save_afterwards
    async def validate_custom_button_label(self, event: ft.ControlEvent):
        value = (event.control.value or "").strip()
        if len(value) > 32:
            event.control.error_text = "Discord button names must be 32 characters or fewer."
            await event.control.update_async()
            return
        event.control.error_text = None
        settings.general.custom_button_label = value

    @save_afterwards
    async def validate_custom_button_url(self, event: ft.ControlEvent):
        value = (event.control.value or "").strip()
        if value:
            parsed_url = urlsplit(value)
            if parsed_url.scheme != "https" or not parsed_url.netloc or parsed_url.username or parsed_url.password:
                event.control.error_text = "Enter a valid HTTPS link."
                await event.control.update_async()
                return
        event.control.error_text = None
        settings.general.custom_button_url = value

    @save_afterwards
    async def reset_journal_path(self, event: ft.ControlEvent):
        self.journal_path.value = DEFAULT_JOURNAL_PATH
        await self.journal_path.update_async()

    @save_afterwards
    async def validate_journal_path(self, event: ft.ControlEvent):
        try:
            settings.general.journal_path = event.control.value
        except ValueError as exc:
            event.page.snack_bar = ft.SnackBar(content=ft.Text(exc.errors()[0]["msg"]))  # type: ignore[attr-defined]
            event.page.snack_bar.open = True
            await event.page.update_async()
            await event.control.focus_async()

    @save_afterwards
    async def set_autotray(self, event: ft.ControlEvent):
        settings.general.auto_tray = event.control.value

    @save_afterwards
    async def set_autoclose(self, event: ft.ControlEvent):
        settings.general.auto_close = event.control.value

    @save_afterwards
    async def set_check_updates(self, event: ft.ControlEvent):
        settings.general.check_updates = event.control.value

    @save_afterwards
    async def set_loglevel(self, event: ft.ControlEvent):
        settings.general.log_level = event.control.value

    def build(self):
        return ft.Card(
            content=ft.Container(
                width=600,
                margin=ft.margin.all(10),
                content=ft.Column(
                    [
                        ft.ListTile(
                            title=ft.Text("General"),
                            trailing=ft.PopupMenuButton(
                                icon=ft.icons.MORE_VERT,
                                items=[
                                    ft.PopupMenuItem(
                                        text="Reset Journal Path",
                                        on_click=self.reset_journal_path,
                                    ),
                                ],
                            ),
                        ),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_AROUND,
                            controls=[
                                ft.Switch(
                                    label="Start to Tray",
                                    value=settings.general.auto_tray,
                                    on_change=self.set_autotray,
                                ),
                                ft.Switch(
                                    label="Close with Game",
                                    value=settings.general.auto_close,
                                    on_change=self.set_autoclose,
                                ),
                                ft.Switch(
                                    label="Check on Startup",
                                    value=settings.general.check_updates,
                                    on_change=self.set_check_updates,
                                ),
                            ],
                        ),
                        ft.Divider(),
                        ft.ListTile(title=ft.Text("Application Updates")),
                        ft.Row(
                            controls=[
                                self.check_updates_button,
                                self.install_update_button,
                            ],
                        ),
                        self.update_status,
                        ft.Divider(),
                        ft.ListTile(title=ft.Text("Custom Discord Button")),
                        ft.Text(
                            "Add one optional button to your Discord Rich Presence. "
                            "Leave either field empty to hide it.",
                            size=12,
                        ),
                        self.custom_button_label,
                        self.custom_button_url,
                        self.journal_path,
                        ft.Dropdown(
                            label="Logging Level",
                            options=[
                                ft.dropdown.Option("Debug"),
                                ft.dropdown.Option("Info"),
                                ft.dropdown.Option("Warning"),
                                ft.dropdown.Option("Error"),
                            ],
                            value=settings.general.log_level,
                            on_change=self.set_loglevel,
                        ),
                    ]
                ),
            )
        )
