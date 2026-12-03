import json
from enum import Enum, auto
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
from loguru import logger

from elite_dangerous_rich_presence import VESSELS_URL
from elite_dangerous_rich_presence.settings_config import settings
from elite_dangerous_rich_presence.util import iso_to_unix


def _load_vessel_data() -> dict[str, Any]:
    """Load the bundled catalogue first, then refresh it from this fork."""
    local_file = Path(__file__).with_name("vessels.json")
    data: dict[str, Any] = {}

    try:
        data = json.loads(local_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("Could not load bundled vessel data: {error}", error=exc)

    try:
        response = httpx.get(VESSELS_URL, timeout=3.0, follow_redirects=True)
        response.raise_for_status()
        remote_data = response.json()
        for key, value in remote_data.items():
            if isinstance(value, dict):
                # Keep local classification for newly separated vehicle types.
                # An older remote catalogue may still list the Nomad under SRVS.
                if key == "SRVS" and data.get("SLVS"):
                    value = {
                        vessel_id: display_name
                        for vessel_id, display_name in value.items()
                        if vessel_id not in data["SLVS"]
                    }
                data[key] = {**data.get(key, {}), **value}
            else:
                data[key] = value

        # SLV classification wins if this installation refreshes against an older
        # catalogue that still places the same identifier in SRVS.
        for vessel_id in data.get("SLVS", {}):
            data.get("SRVS", {}).pop(vessel_id, None)

        logger.debug("Loaded vessel catalogue from the project repository")
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning("Using bundled vessel data. Remote refresh failed: {error}", error=exc)

    return data


_VESSEL_DATA = _load_vessel_data()
SHIPS: dict[str, str] = _VESSEL_DATA.get("SHIPS", {})
SUITS: dict[str, str] = _VESSEL_DATA.get("SUITS", {})
SRVS: dict[str, str] = _VESSEL_DATA.get("SRVS", {})
SLVS: dict[str, str] = _VESSEL_DATA.get("SLVS", {})
FIGHTERS: dict[str, str] = _VESSEL_DATA.get("FIGHTERS", {})
SHIP_IMAGES: dict[str, str] = _VESSEL_DATA.get("SHIP_IMAGES", {})
VESSELS = SHIPS | SUITS | SRVS | SLVS | FIGHTERS

DEFAULT_IMAGE = "elite-dangerous-logo-2018"

WING_CREW_IMAGE = "https://raw.githubusercontent.com/ZidentZ1/Elite-Dangerous-Rich-Presence/feature/2026-ships-and-presence/images/wing-crew-icon.png"
MULTICREW_IMAGE = "https://raw.githubusercontent.com/ZidentZ1/Elite-Dangerous-Rich-Presence/feature/2026-ships-and-presence/images/multicrew-people-icon.png"
MAX_GROUP_SIZE = 4


class Status(Enum):
    LAUNCHER = auto()
    MAIN_MENU = auto()
    DOCKED = auto()
    NORMAL_SPACE = auto()
    SUPERCRUISE = auto()
    LANDED = auto()
    SRV = auto()
    SLV = auto()
    FIGHTER = auto()
    ON_FOOT_STATION = auto()
    ON_FOOT_PLANET = auto()


def _key(value: Any) -> str | None:
    if value is None:
        return None
    return str(value).strip().lower().replace(" ", "_")


def _readable(value: str | None) -> str | None:
    if not value:
        return None
    return value.replace("_", " ").replace("-", " ").title()


def _srv_key(raw_value: Any, localised_value: Any = None) -> str | None:
    """Normalise vehicle IDs while retaining a journal-provided display name."""
    raw = _key(raw_value)
    localised = str(localised_value or "").strip().lower()

    if raw in SRVS:
        return raw
    rhino_key = next(
        (vehicle_key for vehicle_key, name in SRVS.items() if name.lower() == "rhino"),
        "mev_rhino",
    )
    if "rhino" in localised or (raw and "rhino" in raw):
        return rhino_key

    if localised:
        for vehicle_key, display_name in SRVS.items():
            if localised == display_name.lower():
                return vehicle_key

    return raw


def _slv_key(raw_value: Any, localised_value: Any = None) -> str | None:
    """Resolve ship-launched utility vessels such as the Nomad."""
    raw = _key(raw_value)
    localised = str(localised_value or "").strip().lower()

    if raw in SLVS:
        return raw
    if raw == "lander01" or "nomad" in localised:
        return "lander01"
    return None


def _srv_display_name(localised_value: Any, fallback: str | None = None) -> str:
    """Remove the redundant SRV prefix from localized vehicle labels."""
    name = str(localised_value or fallback or "SRV").strip()
    if name.lower().startswith("srv "):
        name = name[4:].strip()
    return name


class EventProcessor:
    def __init__(self) -> None:
        self.reset_state()

    def reset_state(self) -> None:
        self.starsystem = "Launcher"
        self.body: str | None = None
        self.status = Status.LAUNCHER
        self.game_mode: str | None = None
        self.cmdr: str | None = None
        self.power: str | None = None
        self.ship: str | None = None
        self.srv: str | None = None
        self.srv_display: str | None = None
        self.slv: str | None = None
        self.fighter: str | None = None
        self.fighter_id: int | None = None
        self.fighter_types_by_id: dict[int, str] = {}
        self.multicrew_mode: str | None = None
        self.multicrew_size = 0
        self.wing_members: set[str] = set()
        self.multicrew_members: set[str] = set()
        self.multicrew_base_size = 1
        self.secs_elapsed = 0
        self.legacy = False
        self.taxi = False
        self.carrier_name: str | None = None
        self.carrier_callsign: str | None = None
        self.carrier_system: str | None = None
        self.carrier_destination: str | None = None

    async def __call__(self, event: dict[str, Any]) -> None:
        event_name = event.get("event")

        if event_name == "Fileheader":
            timestamp = event.get("timestamp")
            game_version = str(event.get("gameversion", ""))
            logger.info(
                "Elite Dangerous - Version: {version}, Build: {build} - {timestamp}",
                version=game_version,
                build=event.get("build", ""),
                timestamp=timestamp,
            )
            self.reset_state()
            self.legacy = game_version.startswith("3.8")
            self.status = Status.MAIN_MENU
            self.starsystem = "Mainmenu"
            if timestamp:
                self.secs_elapsed = iso_to_unix(timestamp)
            return

        if event_name == "Music" and event.get("MusicTrack") == "MainMenu":
            self.reset_state()
            self.status = Status.MAIN_MENU
            self.starsystem = "Mainmenu"
            return

        if event_name in {"Shutdown", "Launcher"}:
            timestamp = event.get("timestamp")
            self.reset_state()
            if timestamp:
                self.secs_elapsed = iso_to_unix(timestamp)
            return

        if event_name == "LoadGame":
            self.cmdr = event.get("Commander", self.cmdr)
            self.game_mode = event.get("GameMode", self.game_mode)
            ship_key = _key(event.get("Ship"))
            ship_localised = event.get("Ship_Localised")
            slv_key = _slv_key(ship_key, ship_localised)

            if slv_key:
                self.slv = slv_key
                self.srv = None
                self.srv_display = None
                self.status = Status.SLV
            elif ship_key in SRVS:
                self.srv = _srv_key(ship_key, ship_localised)
                self.srv_display = _srv_display_name(
                    ship_localised, SRVS.get(self.srv, _readable(self.srv) or "SRV")
                )
                self.slv = None
                self.status = Status.SRV
            else:
                self.ship = ship_key
                self.srv = None
                self.slv = None
                self.srv_display = None
                if event.get("StartLanded"):
                    self.status = Status.LANDED
            return

        if event_name in {"Loadout", "ShipyardSwap"}:
            ship_key = _key(event.get("Ship"))
            if ship_key:
                self.ship = ship_key
                if self.status is not Status.SRV:
                    self.srv = None
            return

        if event_name == "SuitLoadout":
            self.ship = _key(event.get("SuitName"))
            return

        if event_name in {"Powerplay", "PowerplayJoin"}:
            self.power = event.get("Power", self.power)
            return

        if event_name == "PowerplayDefect":
            self.power = event.get("ToPower", self.power)
            return

        if event_name == "PowerplayLeave":
            self.power = None
            return

        if event_name == "Location":
            self.starsystem = event.get("StarSystem", self.starsystem)
            body = event.get("Body")
            self.body = None
            if body:
                body_name = str(body).replace(self.starsystem, "").strip()
                self.body = f"@ {body_name}" if event.get("BodyType") == "Station" else body_name

            if event.get("Taxi"):
                self.taxi = True
                self.ship = "adder_taxi"

            if event.get("StationType") in {"FleetCarrier", "SquadronCarrier"}:
                self.carrier_system = self.starsystem
                if station_name := event.get("StationName"):
                    self.carrier_callsign = str(station_name).removeprefix("FC ").strip()

            if event.get("Multicrew"):
                self.multicrew_mode = "Multicrew"
                if self.multicrew_size == 0:
                    self.multicrew_base_size = 2
                    self.multicrew_size = 2

            if event.get("Docked"):
                self.status = Status.DOCKED
                station = event.get("StationName")
                if station:
                    self.body = f"@ {station}"
            elif event.get("InSRV"):
                slv_key = _slv_key(event.get("SRVType"), event.get("SRVType_Localised"))
                if slv_key or self.slv:
                    self.slv = slv_key or self.slv
                    self.srv = None
                    self.status = Status.SLV
                else:
                    self.status = Status.SRV
                    self.srv = (
                        _srv_key(event.get("SRVType"), event.get("SRVType_Localised"))
                        or self.srv
                    )
                    if localised_srv := event.get("SRVType_Localised"):
                        self.srv_display = _srv_display_name(localised_srv, self.srv_display)
            elif event.get("OnFoot"):
                if event.get("BodyType") == "Planet":
                    self.status = Status.ON_FOOT_PLANET
                else:
                    self.status = Status.ON_FOOT_STATION
                    if body:
                        self.body = f"@ {body}"
            else:
                self.status = Status.NORMAL_SPACE
            return

        if event_name == "Docked":
            self.status = Status.DOCKED
            station = event.get("StationName")
            if station:
                self.body = f"@ {station}"
            if event.get("StationType") in {"FleetCarrier", "SquadronCarrier"}:
                self.carrier_system = self.starsystem
                if station:
                    self.carrier_callsign = str(station).removeprefix("FC ").strip()
            return

        if event_name == "Undocked":
            self.status = Status.NORMAL_SPACE
            return

        if event_name == "Embark":
            taxi = bool(event.get("Taxi"))
            self.taxi = taxi
            if event.get("OnStation"):
                self.status = Status.DOCKED
                if station := event.get("StationName"):
                    self.body = f"@ {station}"
                if taxi:
                    self.ship = "adder_taxi"
            elif event.get("OnPlanet"):
                if event.get("SRV"):
                    self.status = Status.SLV if self.slv else Status.SRV
                else:
                    self.status = Status.LANDED
                    if taxi:
                        self.ship = "adder_taxi"
            return

        if event_name == "Disembark":
            self.taxi = False if event.get("Taxi") else self.taxi
            self.status = (
                Status.ON_FOOT_STATION
                if event.get("OnStation")
                else Status.ON_FOOT_PLANET
            )
            return

        if event_name in {"SupercruiseEntry"}:
            self.status = Status.SUPERCRUISE
            self.body = None
            return

        if event_name == "FSDJump":
            self.status = Status.SUPERCRUISE
            self.starsystem = event.get("StarSystem", self.starsystem)
            self.body = None
            return

        if event_name == "CarrierJump":
            carrier_system = event.get("StarSystem") or event.get("SystemName")
            if carrier_system:
                self.carrier_system = carrier_system
            self.carrier_destination = None
            if event.get("Docked"):
                if carrier_system:
                    self.starsystem = carrier_system
                    self.carrier_system = carrier_system
                self.status = Status.DOCKED
                if station := event.get("StationName"):
                    self.body = f"@ {station}"
                    if event.get("StationType") in {"FleetCarrier", "SquadronCarrier"}:
                        self.carrier_callsign = str(station).removeprefix("FC ").strip()
            return

        if event_name == "CarrierJumpRequest":
            self.carrier_destination = event.get("SystemName") or event.get("StarSystem")
            return

        if event_name in {"CarrierJumpCancelled"}:
            self.carrier_destination = None
            return

        if event_name in {"CarrierBuy", "CarrierLocation"}:
            carrier_system = (
                event.get("Location")
                or event.get("StarSystem")
                or event.get("SystemName")
            )
            if carrier_system:
                self.carrier_system = carrier_system
            if callsign := event.get("Callsign"):
                self.carrier_callsign = callsign
            return

        if event_name in {"CarrierStats", "CarrierNameChanged", "CarrierNameChange"}:
            if name := event.get("Name"):
                self.carrier_name = name
            if callsign := event.get("Callsign"):
                self.carrier_callsign = callsign
            return

        if event_name == "ApproachBody":
            if body := event.get("Body"):
                self.body = str(body).replace(self.starsystem, "").strip()
            return

        if event_name == "LeaveBody":
            self.body = None
            return

        if event_name == "SupercruiseExit":
            self.status = Status.NORMAL_SPACE
            body = event.get("Body")
            if body:
                body_name = str(body).replace(self.starsystem, "").strip()
                self.body = f"@ {body_name}" if event.get("BodyType") == "Station" else body_name
            return

        if event_name == "Liftoff" and event.get("PlayerControlled", True):
            self.status = Status.NORMAL_SPACE
            return

        if event_name == "Touchdown" and event.get("PlayerControlled", True) and event.get("OnPlanet", True):
            self.status = Status.LANDED
            return

        if event_name == "LaunchSRV":
            slv_key = _slv_key(event.get("SRVType"), event.get("SRVType_Localised"))
            if slv_key:
                self.status = Status.SLV
                self.slv = slv_key
                self.srv = None
                self.srv_display = None
            else:
                self.status = Status.SRV
                self.srv = _srv_key(event.get("SRVType"), event.get("SRVType_Localised"))
                self.srv_display = _srv_display_name(
                    event.get("SRVType_Localised"), SRVS.get(self.srv or "", "SRV")
                )
                self.slv = None
            return

        if event_name == "RestockVehicle":
            # RestockVehicle identifies the fighter model and its hangar ID.
            # LaunchFighter later supplies that same ID when the player launches it.
            fighter_type = _key(event.get("Type"))
            fighter_id = event.get("ID")
            if fighter_type in FIGHTERS and fighter_id is not None:
                try:
                    self.fighter_types_by_id[int(fighter_id)] = fighter_type
                except (TypeError, ValueError):
                    logger.debug("Ignoring invalid fighter ID: {fighter_id}", fighter_id=fighter_id)
            return

        if event_name == "LaunchFighter" and event.get("PlayerControlled", False):
            loadout = str(event.get("Loadout", "")).strip().lower()

            # Frontier logs the Nomad using LaunchFighter on some game builds.
            # Its loadout names are distinct from standard SLF loadout names.
            if loadout in {"base", "galactic", "stellar"}:
                self.status = Status.SLV
                self.slv = "lander01"
                self.srv = None
                self.srv_display = None
                self.fighter = None
                self.fighter_id = None
                return

            raw_fighter_id = event.get("ID")
            try:
                fighter_id = int(raw_fighter_id) if raw_fighter_id is not None else None
            except (TypeError, ValueError):
                fighter_id = None

            self.status = Status.FIGHTER
            self.fighter_id = fighter_id
            self.fighter = (
                self.fighter_types_by_id.get(fighter_id)
                if fighter_id is not None
                else None
            )
            self.srv = None
            self.srv_display = None
            self.slv = None
            return

        if event_name in {"DockFighter", "FighterDestroyed"}:
            event_fighter_id = event.get("ID")
            if (
                event_name == "DockFighter"
                or self.fighter_id is None
                or event_fighter_id is None
                or str(event_fighter_id) == str(self.fighter_id)
            ):
                self.fighter = None
                self.fighter_id = None
                if self.status is Status.FIGHTER:
                    self.status = Status.NORMAL_SPACE
            return

        if event_name in {"DockSRV", "SRVDestroyed"}:
            self.status = Status.LANDED
            self.srv = None
            self.slv = None
            self.srv_display = None
            return

        if event_name in {"DropShipDeploy", "DropShipDeployed"}:
            if event.get("OnStation"):
                self.status = Status.ON_FOOT_STATION
            elif event.get("OnPlanet"):
                self.status = Status.ON_FOOT_PLANET
            return

        if event_name == "WingJoin":
            self.multicrew_mode = "Wing"
            others = event.get("Others", [])
            self.wing_members = {
                str(name).strip()
                for name in others
                if isinstance(name, str) and name.strip()
            } if isinstance(others, list) else set()
            self.multicrew_members.clear()
            self.multicrew_base_size = 1
            self.multicrew_size = min(MAX_GROUP_SIZE, 1 + len(self.wing_members))
            return

        if event_name == "WingAdd":
            self.multicrew_mode = "Wing"
            name = event.get("Name")
            if isinstance(name, str) and name.strip():
                self.wing_members.add(name.strip())
            self.multicrew_size = min(MAX_GROUP_SIZE, 1 + len(self.wing_members))
            return

        if event_name == "WingLeave":
            self.multicrew_mode = None
            self.multicrew_size = 0
            self.wing_members.clear()
            return

        if event_name == "JoinACrew":
            self.multicrew_mode = "Multicrew"
            self.wing_members.clear()
            self.multicrew_members.clear()
            captain = event.get("Captain")
            if isinstance(captain, str) and captain.strip():
                self.multicrew_members.add(captain.strip())
            self.multicrew_base_size = 2
            self.multicrew_size = 2
            return

        if event_name == "CrewMemberJoins":
            if self.multicrew_mode != "Multicrew":
                self.multicrew_mode = "Multicrew"
                self.multicrew_members.clear()
                self.multicrew_base_size = 1
            crew_member = event.get("Crew")
            if isinstance(crew_member, str) and crew_member.strip():
                self.multicrew_members.add(crew_member.strip())
            self.multicrew_size = min(
                MAX_GROUP_SIZE,
                max(self.multicrew_base_size, 1 + len(self.multicrew_members)),
            )
            return

        if event_name in {"CrewMemberQuits", "KickCrewMember"}:
            crew_member = event.get("Crew")
            if isinstance(crew_member, str) and crew_member.strip():
                self.multicrew_members.discard(crew_member.strip())
            if self.multicrew_mode == "Multicrew":
                self.multicrew_size = min(
                    MAX_GROUP_SIZE,
                    max(self.multicrew_base_size, 1 + len(self.multicrew_members)),
                )
            return

        if event_name in {"EndCrewSession", "QuitACrew"}:
            self.multicrew_mode = None
            self.multicrew_size = 0
            self.wing_members.clear()
            self.multicrew_members.clear()
            self.multicrew_base_size = 1
            return

    def rpc_dict(self) -> dict[str, Any]:
        state: list[str] = []
        large_text: list[str] = []
        details: str | None = None
        start: str | None = None
        large_image = DEFAULT_IMAGE
        small_image: str | None = None
        small_text: str | None = None
        conf = settings.rich_presence

        if self.multicrew_mode == "Wing":
            small_image = WING_CREW_IMAGE
        elif self.multicrew_mode == "Multicrew":
            small_image = MULTICREW_IMAGE

        if self.multicrew_mode and conf.multicrew_mode:
            small_text = self.multicrew_mode

        if self.multicrew_mode and conf.multicrew_size and self.multicrew_size:
            if conf.gamemode and self.game_mode:
                state.append(f"{self.game_mode} ({self.multicrew_size} of {MAX_GROUP_SIZE})")
            else:
                state.append(f"{self.multicrew_size} of {MAX_GROUP_SIZE}")
        elif conf.gamemode and self.game_mode:
            state.append(self.game_mode)
        if conf.cmdr and self.cmdr:
            large_text.append(f"CMDR {self.cmdr}")

        if self.status is Status.FIGHTER:
            active_vessel = self.fighter
        elif self.status is Status.SLV and self.slv:
            active_vessel = self.slv
        elif self.status is Status.SRV and self.srv:
            active_vessel = self.srv
        else:
            active_vessel = self.ship

        if self.status is Status.FIGHTER:
            active_name = FIGHTERS.get(self.fighter or "", "Ship-Launched Fighter")
        else:
            active_name = (
                self.srv_display
                if self.status is Status.SRV and self.srv_display
                else VESSELS.get(active_vessel or "", _readable(active_vessel))
            )
        if conf.ship_text and active_name:
            large_text.append(active_name)

        if getattr(conf, "carrier_info", True) and (
            self.carrier_name or self.carrier_callsign or self.carrier_system
        ):
            # CarrierLocation can arrive before the carrier name. Show a generic
            # label until CarrierStats or a rename event supplies the actual name.
            carrier_label = self.carrier_name or "Fleet Carrier"
            large_text.append(carrier_label)

        if conf.time_elapsed and self.secs_elapsed:
            start = str(self.secs_elapsed)

        if conf.location:
            details = self.starsystem
            if self.body:
                details = f"{details} {self.body}"

            match self.status:
                case Status.DOCKED:
                    details += " - Docked"
                case Status.NORMAL_SPACE:
                    details += " - Normal Space"
                case Status.SUPERCRUISE:
                    details += " - Supercruise"
                case Status.LANDED:
                    details += " - Landed"
                case Status.SRV:
                    srv_name = self.srv_display or SRVS.get(
                        self.srv or "", _readable(self.srv) or "Vehicle"
                    )
                    details += f" - {srv_name}"
                case Status.SLV:
                    details += f" - {SLVS.get(self.slv or '', 'Ship-launched vessel')}"
                case Status.FIGHTER:
                    details += f" - {FIGHTERS.get(self.fighter or '', 'Ship-Launched Fighter')}"
                case Status.ON_FOOT_STATION:
                    details += " - On Station"
                case Status.ON_FOOT_PLANET:
                    details += " - On Planet"

        if conf.ship_icon and active_vessel:
            large_image = SHIP_IMAGES.get(active_vessel, DEFAULT_IMAGE)

        rpc: dict[str, Any] = {
            "state": " | ".join(state) or None,
            "details": details,
            "start": start,
            "large_text": " | ".join(large_text)[:128] or None,
            "large_image": large_image,
            "small_text": small_text,
            "small_image": small_image,
        }

        # Only include buttons when a valid custom button is configured.
        # pypresence serializes an empty list, which Discord rejects.
        button_label = settings.general.custom_button_label.strip()
        button_url = settings.general.custom_button_url.strip()
        parsed_url = urlsplit(button_url)
        if (
            button_label
            and len(button_label) <= 32
            and len(button_url) <= 512
            and parsed_url.scheme == "https"
            and parsed_url.netloc
        ):
            rpc["buttons"] = [{"label": button_label, "url": button_url}]

        return rpc
