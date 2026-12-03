"""Exercise journal events added by the fork.

These tests run on Windows because the application targets Windows and its settings
module reads the current user's USERPROFILE to locate the journal directory.
"""
import unittest

from elite_dangerous_rich_presence.settings_config import settings
from elite_dangerous_rich_presence.event_processor import (
    EventProcessor,
    SHIP_IMAGES,
    Status,
    WING_CREW_IMAGE,
    MULTICREW_IMAGE,
)


class EventProcessorTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.processor = EventProcessor()


    async def test_custom_discord_button_uses_user_configured_name_and_https_link(self):
        previous_label = settings.general.custom_button_label
        previous_url = settings.general.custom_button_url
        try:
            settings.general.custom_button_label = "View Inara Profile"
            settings.general.custom_button_url = "https://inara.cz/elite/cmdr/383562/"
            rpc = self.processor.rpc_dict()
            self.assertEqual(
                rpc["buttons"],
                [{
                    "label": "View Inara Profile",
                    "url": "https://inara.cz/elite/cmdr/383562/",
                }],
            )
        finally:
            settings.general.custom_button_label = previous_label
            settings.general.custom_button_url = previous_url

    async def test_custom_discord_button_is_omitted_until_both_fields_are_valid(self):
        previous_label = settings.general.custom_button_label
        previous_url = settings.general.custom_button_url
        try:
            settings.general.custom_button_label = "View Inara Profile"
            settings.general.custom_button_url = ""
            self.assertNotIn("buttons", self.processor.rpc_dict())

            settings.general.custom_button_url = "http://inara.cz/elite/cmdr/383562/"
            self.assertNotIn("buttons", self.processor.rpc_dict())

            settings.general.custom_button_label = ""
            settings.general.custom_button_url = ""
            self.assertNotIn("buttons", self.processor.rpc_dict())
        finally:
            settings.general.custom_button_label = previous_label
            settings.general.custom_button_url = previous_url

    async def test_nomad_load_game_is_ship_launched_vessel(self):
        await self.processor({
            "event": "LoadGame",
            "Commander": "TestCommander",
            "Ship": "Lander01",
            "Ship_Localised": "Nomad",
            "GameMode": "Solo",
        })
        self.assertEqual(self.processor.status, Status.SLV)
        self.assertEqual(self.processor.slv, "lander01")
        self.assertIsNone(self.processor.srv)
        self.assertEqual(self.processor.rpc_dict()["large_image"], SHIP_IMAGES["lander01"])

    async def test_nomad_launch_fighter_event_is_not_a_fighter_or_srv(self):
        await self.processor({
            "event": "LaunchFighter",
            "PlayerControlled": True,
            "Loadout": "galactic",
            "ID": 173,
        })
        self.assertEqual(self.processor.status, Status.SLV)
        self.assertEqual(self.processor.slv, "lander01")
        self.assertIsNone(self.processor.srv)

    async def test_rhino_is_handled_as_srv(self):
        await self.processor({
            "event": "LaunchSRV",
            "PlayerControlled": True,
            "SRVType": "MEV_Rhino",
            "SRVType_Localised": "SRV Rhino",
        })
        self.assertEqual(self.processor.status, Status.SRV)
        self.assertEqual(self.processor.srv, "mev_rhino")
        self.assertEqual(self.processor.srv_display, "Rhino")
        self.assertIsNone(self.processor.slv)

    async def test_fleet_carrier_presence(self):
        await self.processor({
            "event": "Location",
            "StarSystem": "Synuefe NL-N c23-4",
            "Docked": True,
            "StationName": "FC P07-V3L",
            "StationType": "FleetCarrier",
        })
        await self.processor({
            "event": "CarrierStats",
            "Name": "Andersen",
            "Callsign": "P07-V3L",
        })
        await self.processor({
            "event": "CarrierJumpRequest",
            "SystemName": "Colonia",
        })

        self.assertEqual(self.processor.carrier_name, "Andersen")
        self.assertEqual(self.processor.carrier_callsign, "P07-V3L")
        self.assertEqual(self.processor.carrier_system, "Synuefe NL-N c23-4")
        self.assertEqual(self.processor.carrier_destination, "Colonia")
        self.assertIn("Andersen", self.processor.rpc_dict()["large_text"])
        self.assertNotIn("Colonia", self.processor.rpc_dict()["large_text"])

    async def test_carrier_location_shows_fallback_until_carrier_name_is_known(self):
        await self.processor({
            "event": "CarrierLocation",
            "CarrierType": "FleetCarrier",
            "CarrierID": 123456,
            "StarSystem": "Mendindui",
            "SystemAddress": 4482100368074,
            "BodyID": 29,
        })

        rpc = self.processor.rpc_dict()
        self.assertIn("Fleet Carrier", rpc["large_text"])

        await self.processor({
            "event": "CarrierStats",
            "Name": "Andersen",
            "Callsign": "P07-V3L",
        })
        rpc = self.processor.rpc_dict()
        self.assertIn("Andersen", rpc["large_text"])
        self.assertNotIn("Fleet Carrier", rpc["large_text"])

    async def test_game_mode_stays_visible_until_wing_and_wing_count_uses_four_maximum(self):
        await self.processor({
            "event": "LoadGame",
            "Commander": "TestCommander",
            "Ship": "sidewinder",
            "GameMode": "Open",
        })
        rpc = self.processor.rpc_dict()
        self.assertEqual(rpc["state"], "Open")
        self.assertIsNone(rpc["small_image"])

        await self.processor({"event": "WingJoin", "Others": ["Wingmate One"]})
        rpc = self.processor.rpc_dict()
        self.assertEqual(rpc["small_image"], WING_CREW_IMAGE)
        self.assertEqual(rpc["small_text"], "Wing")
        self.assertEqual(rpc["state"], "Open (2 of 4)")

        await self.processor({"event": "WingAdd", "Name": "Wingmate Two"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (3 of 4)")

        await self.processor({"event": "WingAdd", "Name": "Wingmate Three"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (4 of 4)")

        # Repeated WingAdd entries must not inflate the displayed member count.
        await self.processor({"event": "WingAdd", "Name": "Wingmate Three"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (4 of 4)")

        await self.processor({"event": "WingLeave"})
        rpc = self.processor.rpc_dict()
        self.assertEqual(rpc["state"], "Open")
        self.assertIsNone(rpc["small_image"])
        self.assertIsNone(rpc["small_text"])

    async def test_multicrew_uses_people_icon_and_tracks_known_crew_members(self):
        await self.processor({
            "event": "LoadGame",
            "Commander": "TestCommander",
            "Ship": "sidewinder",
            "GameMode": "Open",
        })
        await self.processor({"event": "JoinACrew", "Captain": "Captain"})
        rpc = self.processor.rpc_dict()
        self.assertEqual(rpc["small_image"], MULTICREW_IMAGE)
        self.assertEqual(rpc["small_text"], "Multicrew")
        self.assertEqual(rpc["state"], "Open (2 of 4)")

        await self.processor({"event": "CrewMemberJoins", "Crew": "Third"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (3 of 4)")

        await self.processor({"event": "CrewMemberJoins", "Crew": "Fourth"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (4 of 4)")

        # The crew count is capped at four and duplicate join events are ignored.
        await self.processor({"event": "CrewMemberJoins", "Crew": "Fourth"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (4 of 4)")

        await self.processor({"event": "CrewMemberQuits", "Crew": "Third"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (3 of 4)")

        await self.processor({"event": "KickCrewMember", "Crew": "Fourth"})
        self.assertEqual(self.processor.rpc_dict()["state"], "Open (2 of 4)")

        await self.processor({"event": "QuitACrew"})
        rpc = self.processor.rpc_dict()
        self.assertEqual(rpc["state"], "Open")
        self.assertIsNone(rpc["small_image"])
        self.assertIsNone(rpc["small_text"])

    async def test_helm_crew_member_events_start_and_count_multicrew(self):
        await self.processor({"event": "CrewMemberJoins", "Crew": "Crewmate"})
        rpc = self.processor.rpc_dict()
        self.assertEqual(rpc["small_image"], MULTICREW_IMAGE)
        self.assertEqual(rpc["state"], "2 of 4")

        await self.processor({"event": "CrewMemberJoins", "Crew": "Second"})
        self.assertEqual(self.processor.rpc_dict()["state"], "3 of 4")

    async def test_conflict_zone_drop_ship_deploy_keeps_on_foot_status(self):
        await self.processor({
            "event": "DropShipDeploy",
            "OnPlanet": True,
            "OnStation": False,
        })
        self.assertEqual(self.processor.status, Status.ON_FOOT_PLANET)

    async def test_new_ship_journal_identifier_sets_ship_image(self):
        await self.processor({
            "event": "LoadGame",
            "Commander": "TestCommander",
            "Ship": "AnacondaMkII",
            "GameMode": "Solo",
        })
        self.assertEqual(self.processor.ship, "anacondamkii")
        await self.processor({"event": "Loadout", "Ship": "AnacondaMkII"})
        self.assertEqual(
            self.processor.rpc_dict()["large_image"],
            SHIP_IMAGES["anacondamkii"],
        )


    async def test_unmapped_vehicle_uses_default_presence_icon(self):
        await self.processor({
            "event": "LoadGame",
            "Commander": "TestCommander",
            "Ship": "UnknownFutureVessel",
            "GameMode": "Solo",
        })
        self.assertEqual(
            self.processor.rpc_dict()["large_image"],
            "elite-dangerous-logo-2018",
        )


    async def test_all_six_fighters_are_resolved_from_restock_and_launch_events(self):
        fighter_cases = [
            ("federation_fighter", "F63 Condor"),
            ("empire_fighter", "GU-97"),
            ("independent_fighter", "Taipan"),
            ("gdn_hybrid_fighter_v1", "XG7 Trident"),
            ("gdn_hybrid_fighter_v2", "XG8 Javelin"),
            ("gdn_hybrid_fighter_v3", "XG9 Lance"),
        ]

        for index, (fighter_type, display_name) in enumerate(fighter_cases, start=100):
            await self.processor({
                "event": "RestockVehicle",
                "Type": fighter_type,
                "Loadout": "zero",
                "ID": index,
                "Count": 1,
            })
            await self.processor({
                "event": "LaunchFighter",
                "Loadout": "zero",
                "ID": index,
                "PlayerControlled": True,
            })

            self.assertEqual(self.processor.status, Status.FIGHTER)
            self.assertEqual(self.processor.fighter, fighter_type)
            self.assertIn(display_name, self.processor.rpc_dict()["large_text"])
            # No per-fighter official direct image URLs have been verified yet.
            self.assertEqual(
                self.processor.rpc_dict()["large_image"],
                "elite-dangerous-logo-2018",
            )

            await self.processor({"event": "DockFighter", "ID": index})
            self.assertNotEqual(self.processor.status, Status.FIGHTER)

    async def test_unknown_fighter_id_uses_generic_fighter_label(self):
        await self.processor({
            "event": "LaunchFighter",
            "Loadout": "one",
            "ID": 999,
            "PlayerControlled": True,
        })
        self.assertEqual(self.processor.status, Status.FIGHTER)
        self.assertIn("Ship-Launched Fighter", self.processor.rpc_dict()["large_text"])
        self.assertEqual(
            self.processor.rpc_dict()["large_image"],
            "elite-dangerous-logo-2018",
        )


if __name__ == "__main__":
    unittest.main()
