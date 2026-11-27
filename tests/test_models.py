from dataclasses import FrozenInstanceError, replace
from datetime import date
from unittest import TestCase

from aviation_catalog.errors import InvalidPartError
from aviation_catalog.models import AircraftPart
from tests.helpers import make_parts


class TestAircraftPart(TestCase):
    def test_create_valid_part(self) -> None:
        part = AircraftPart(
            item_id=" AP-010 ",
            name=" Подшипник ",
            category=" Шасси ",
            year=2024,
            manufacturer=" Завод Альфа ",
            mass_kg=2,
        )
        self.assertEqual(part.item_id, "AP-010")
        self.assertEqual(part.name, "Подшипник")
        self.assertEqual(part.category, "Шасси")
        self.assertEqual(part.year, 2024)
        self.assertEqual(part.manufacturer, "Завод Альфа")
        self.assertEqual(part.mass_kg, 2)

    def test_reject_invalid_part(self) -> None:
        part = make_parts()[0]
        cases = [
            ("item_id", "  "),
            ("name", ""),
            ("category", None),
            ("manufacturer", 100),
            ("year", 1899),
            ("year", date.today().year + 1),
            ("year", "2024"),
            ("year", True),
            ("mass_kg", 0),
            ("mass_kg", -0.5),
            ("mass_kg", "0.85"),
            ("mass_kg", True),
            ("mass_kg", float("inf")),
            ("mass_kg", float("nan")),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                with self.assertRaisesRegex(InvalidPartError, field):
                    replace(part, **{field: value})

    def test_part_id_cannot_be_changed(self) -> None:
        part = make_parts()[0]
        with self.assertRaises(FrozenInstanceError):
            part.item_id = "AP-010"
