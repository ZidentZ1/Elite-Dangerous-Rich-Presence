"""Validate the bundled vessel catalogue without importing Windows-only UI modules."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "elite_dangerous_rich_presence" / "vessels.json"


class VesselCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.ships = cls.data["SHIPS"]
        cls.srvs = cls.data["SRVS"]
        cls.slvs = cls.data["SLVS"]
        cls.images = cls.data["SHIP_IMAGES"]

    def test_new_ship_journal_identifiers(self):
        expected = {
            "lakonminer": "Type-11 Prospector",
            "explorer_nx": "Caspian Explorer",
            "smallcombat01_nx": "Kestrel Mk II",
            "mediumtransport01": "Lynx Highliner",
            "anacondamkii": "Anaconda Mk II",
        }
        for journal_id, display_name in expected.items():
            with self.subTest(journal_id=journal_id):
                self.assertEqual(self.ships[journal_id], display_name)

    def test_nomad_is_a_ship_launched_vessel_not_an_srv(self):
        self.assertEqual(self.slvs["lander01"], "Nomad")
        self.assertNotIn("lander01", self.srvs)

    def test_rhino_is_an_srv(self):
        self.assertEqual(self.srvs["mev_rhino"], "Rhino")

    def test_new_vessel_image_mappings_reference_known_vessels(self):
        known_vessels = (
            set(self.ships)
            | set(self.data["SUITS"])
            | set(self.srvs)
            | set(self.slvs)
        )
        for vessel_id, image_url in self.images.items():
            with self.subTest(vessel_id=vessel_id):
                self.assertIn(vessel_id, known_vessels)
                self.assertTrue(image_url.startswith("https://"))
                self.assertTrue(image_url.lower().endswith(
                    (".png", ".jpg", ".jpeg", ".webp", ".gif")
                ) or "?" in image_url)


if __name__ == "__main__":
    unittest.main()
