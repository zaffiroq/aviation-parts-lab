from aviation_catalog.errors import (
    DuplicateIdError,
    InvalidPartError,
    PartNotFoundError,
)
from aviation_catalog.models import AircraftPart


# Хранит детали по ID и обходит их в порядке добавления.
class AircraftCatalog:
    def __init__(self) -> None:
        self._items: dict[str, AircraftPart] = {}

    def add(self, item: AircraftPart) -> None:
        if not isinstance(item, AircraftPart):
            raise InvalidPartError("В каталог можно добавить только AircraftPart.")
        if item.item_id in self._items:
            raise DuplicateIdError(f"Деталь с ID {item.item_id!r} уже есть.")
        self._items[item.item_id] = item

    def get(self, item_id: str) -> AircraftPart:
        try:
            return self._items[item_id]
        except KeyError:
            raise PartNotFoundError(f"Деталь с ID {item_id!r} не найдена.") from None

    def remove(self, item_id: str) -> AircraftPart:
        try:
            return self._items.pop(item_id)
        except KeyError:
            raise PartNotFoundError(f"Деталь с ID {item_id!r} не найдена.") from None

    def find_by_category(self, category: str) -> tuple[AircraftPart, ...]:
        category = category.strip().casefold()
        matches = []

        for item in self._items.values():
            if item.category.casefold() == category:
                matches.append(item)

        return tuple(matches)

    def find_by_name(self, query: str) -> tuple[AircraftPart, ...]:
        query = query.strip().casefold()
        if not query:
            return ()

        matches = []
        for item in self._items.values():
            if query in item.name.casefold():
                matches.append(item)

        return tuple(matches)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(tuple(self._items.values()))

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items

    # Заменяет содержимое только после проверки всех новых деталей.
    def replace_all(self, items) -> None:
        temporary = AircraftCatalog()
        for item in items:
            temporary.add(item)
        self._items = temporary._items
