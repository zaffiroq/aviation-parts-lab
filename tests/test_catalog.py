from dataclasses import replace
from unittest import TestCase

from aviation_catalog.catalog import AircraftCatalog
from aviation_catalog.errors import (
    DuplicateIdError,
    InvalidPartError,
    PartNotFoundError,
)
from tests.helpers import make_catalog, make_parts


class TestAircraftCatalog(TestCase):
    def setUp(self) -> None:
        self.parts = make_parts()
        self.catalog = make_catalog(self.parts)

    def test_add_get_remove(self) -> None:
        catalog = AircraftCatalog()
        part = self.parts[0]
        self.assertEqual(len(catalog), 0)
        self.assertNotIn(part.item_id, catalog)

        self.assertIsNone(catalog.add(part))
        self.assertEqual(len(catalog), 1)
        self.assertIn(part.item_id, catalog)
        self.assertEqual(catalog.get(part.item_id), part)

        self.assertEqual(catalog.remove(part.item_id), part)
        self.assertNotIn(part.item_id, catalog)
        self.assertEqual(len(catalog), 0)

    def test_duplicate_keeps_original(self) -> None:
        original = self.parts[0]
        duplicate = replace(original, name="Другая деталь с тем же ID")
        with self.assertRaises(DuplicateIdError):
            self.catalog.add(duplicate)
        self.assertEqual(self.catalog.get(original.item_id), original)
        self.assertEqual(tuple(self.catalog), self.parts)

    def test_reject_object_of_wrong_type(self) -> None:
        with self.assertRaises(InvalidPartError):
            self.catalog.add("AP-010")
        self.assertEqual(tuple(self.catalog), self.parts)

    def test_missing_id(self) -> None:
        with self.assertRaises(PartNotFoundError):
            self.catalog.get("AP-999")
        with self.assertRaises(PartNotFoundError):
            self.catalog.remove("AP-999")
        self.assertEqual(tuple(self.catalog), self.parts)

    def test_find_by_category(self) -> None:
        self.assertEqual(
            self.catalog.find_by_category("  дВиГаТеЛь "),
            (self.parts[0], self.parts[2]),
        )
        self.assertEqual(self.catalog.find_by_category("Двиг"), ())

    def test_find_by_name(self) -> None:
        self.assertEqual(self.catalog.find_by_name("  ТуРБ "), (self.parts[0],))
        self.assertEqual(self.catalog.find_by_name("шасси"), ())
        self.assertEqual(self.catalog.find_by_name(" "), ())

    def test_iteration_and_reinsertion_order(self) -> None:
        self.assertEqual(tuple(self.catalog), self.parts)
        first, second, third = self.parts
        part = self.catalog.remove(second.item_id)
        self.catalog.add(part)
        self.assertEqual(tuple(self.catalog), (first, third, second))
