"""Filter relevant Elite Dangerous journal events for local diagnostics."""
import json
import os
from pathlib import Path

journal_dir = Path(
    os.environ["USERPROFILE"],
    "Saved Games",
    "Frontier Developments",
    "Elite Dangerous",
)

out_dir = Path("./filtered_journals")

filter_events = {
    "Fileheader",
    "Shutdown",
    "Commander",
    "NewCommander",
    "Loadout",
    "LoadGame",
    "Powerplay",
    "ApproachBody",
    "Docked",
    "FSDJump",
    "LeaveBody",
    "Liftoff",
    "Location",
    "SupercruiseExit",
    "SupercruiseEntry",
    "Touchdown",
    "Undocked",
    "Interdicted",
    "Interdiction",
    "SRVDestroyed",
    "ShipyardSwap",
    "PowerplayDefect",
    "PowerplayJoin",
    "PowerplayLeave",
    "CarrierBuy",
    "CarrierJump",
    "CarrierJumpRequest",
    "CarrierJumpCancelled",
    "CarrierLocation",
    "CarrierStats",
    "CarrierNameChanged",
    "CarrierNameChange",
    "DropShipDeploy",
    "DropShipDeployed",
    "Embark",
    "Disembark",
    "SuitLoadout",
    "ApproachSettlement",
    "Continued",
    "CrewMemberJoins",
    "CrewMemberQuits",
    "DockFighter",
    "DockSRV",
    "EndCrewSession",
    "JoinACrew",
    "KickCrewMember",
    "LaunchFighter",
    "LaunchSRV",
    "QuitACrew",
    "VehicleSwitch",
    "WingAdd",
    "WingJoin",
    "WingLeave",
}

out_dir.mkdir(parents=True, exist_ok=True)

for entry in out_dir.iterdir():
    if entry.is_file():
        entry.unlink()

for entry in journal_dir.glob("Journal*.log"):
    data: list[dict] = []
    for line in entry.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("event") in filter_events:
            data.append(event)

    out_file = out_dir / f"{entry.stem}.json"
    out_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
