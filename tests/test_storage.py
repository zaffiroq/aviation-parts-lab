import json
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from aviation_catalog.errors import (
    CorruptedFileError,
    UnsupportedFormatVersionError,
)
from aviation_catalog.storage import (
    load_catalog,
    load_into,
    save_catalog,
)
from tests.helpers import make_catalog, make_parts


class TestStorage(TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "catalog.json"
        self.parts = make_parts()
        self.catalog = make_catalog(self.parts)

    def test_round_trip(self) -> None:
        save_catalog(self.catalog, self.path)

        document = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(document["format_version"], 1)
        self.assertEqual(document["items"], [asdict(part) for part in self.parts])
        self.assertEqual(tuple(load_catalog(self.path)), self.parts)

    def test_load_into_replaces_existing_contents(self) -> None:
        new_part = replace(self.parts[0], item_id="AP-100")
        document = {"format_version": 1, "items": [asdict(new_part)]}
        self.path.write_text(json.dumps(document), encoding="utf-8")

        load_into(self.catalog, self.path)

        self.assertEqual(tuple(self.catalog), (new_part,))
        self.assertNotIn("AP-001", self.catalog)

    def test_corrupted_file(self) -> None:
        cases = [
            b'{"items": [',
            b"\xff",
            b"[]",
            b'{"items":[]}',
            b'{"format_version":true,"items":[]}',
            b'{"format_version":1,"items":{}}',
            b'{"format_version":1,"items":[{}]}',
        ]
        for content in cases:
            with self.subTest(content=content):
                self.path.write_bytes(content)
                with self.assertRaises(CorruptedFileError):
                    load_catalog(self.path)

    def test_unsupported_version(self) -> None:
        self.path.write_text('{"format_version":999,"items":[]}', encoding="utf-8")
        with self.assertRaises(UnsupportedFormatVersionError):
            load_catalog(self.path)

    def test_load_error_keeps_existing_catalog(self) -> None:
        first_item = asdict(replace(self.parts[0], item_id="AP-100"))
        cases = {
            "неверная масса": {**first_item, "item_id": "AP-101", "mass_kg": -5},
            "повтор ID": first_item,
        }
        for problem, second_item in cases.items():
            with self.subTest(problem=problem):
                document = {"format_version": 1, "items": [first_item, second_item]}
                self.path.write_text(json.dumps(document), encoding="utf-8")

                with self.assertRaises(CorruptedFileError):
                    load_into(self.catalog, self.path)

                self.assertEqual(tuple(self.catalog), self.parts)
                self.assertNotIn("AP-100", self.catalog)
                self.assertEqual(self.catalog.get("AP-001"), self.parts[0])
