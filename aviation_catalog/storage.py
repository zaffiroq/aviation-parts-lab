import json
from dataclasses import asdict, fields

from aviation_catalog.catalog import AircraftCatalog
from aviation_catalog.errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidPartError,
    UnsupportedFormatVersionError,
)
from aviation_catalog.models import AircraftPart

FORMAT_VERSION = 1
PART_FIELDS = {field.name for field in fields(AircraftPart)}


def save_catalog(catalog: AircraftCatalog, path) -> None:
    document = {
        "format_version": FORMAT_VERSION,
        "items": [asdict(item) for item in catalog],
    }
    content = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False)
    with open(path, "w", encoding="utf-8") as file:
        file.write(content + "\n")


def _read_document(path) -> list[object]:
    # Чтение файла и разбор JSON
    try:
        with open(path, encoding="utf-8") as file:
            content = file.read()
    except UnicodeDecodeError as error:
        raise CorruptedFileError("Файл должен быть в кодировке UTF-8.") from error

    try:
        document = json.loads(content)
    except (ValueError, RecursionError) as error:
        raise CorruptedFileError("Не удалось разобрать JSON.") from error

    # Проверка корня документа и версии формата
    if not isinstance(document, dict):
        raise CorruptedFileError("Корень JSON должен быть объектом.")

    version = document.get("format_version")
    if type(version) is not int:
        raise CorruptedFileError("Поле format_version должно быть целым числом.")
    if version != FORMAT_VERSION:
        raise UnsupportedFormatVersionError(f"Версия {version} не поддерживается.")

    # Проверка списка записей
    items = document.get("items")
    if set(document) != {"format_version", "items"} or not isinstance(items, list):
        raise CorruptedFileError(
            "Документ версии 1 должен содержать версию и список items."
        )
    return items


def _parse_parts(records: list[object]):
    for number, record in enumerate(records, start=1):
        if not isinstance(record, dict) or set(record) != PART_FIELDS:
            raise CorruptedFileError(f"Запись №{number}: неверный набор полей детали.")
        try:
            part = AircraftPart(**record)
        except InvalidPartError as error:
            raise CorruptedFileError(f"Запись №{number}: {error}") from error
        yield part


# Заменяет содержимое каталога после проверки всех записей.
def load_into(catalog: AircraftCatalog, path) -> None:
    records = _read_document(path)
    try:
        catalog.replace_all(_parse_parts(records))
    except DuplicateIdError as error:
        raise CorruptedFileError(f"Повтор ID в файле: {error}") from error


# Загружает файл в новый каталог.
def load_catalog(path) -> AircraftCatalog:
    catalog = AircraftCatalog()
    load_into(catalog, path)
    return catalog
