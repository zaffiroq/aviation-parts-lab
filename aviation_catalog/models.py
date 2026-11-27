from dataclasses import dataclass
from datetime import date

from aviation_catalog.errors import InvalidPartError


# Одна запись о детали в каталоге.
@dataclass(frozen=True)
class AircraftPart:
    item_id: str
    name: str
    category: str
    year: int
    manufacturer: str
    mass_kg: float

    def __post_init__(self) -> None:
        # Проверка строковых полей и удаление пробелов по краям
        text_fields = ("item_id", "name", "category", "manufacturer")
        for field_name in text_fields:
            value = getattr(self, field_name)
            if not isinstance(value, str):
                raise InvalidPartError(f"{field_name}: нужна непустая строка.")

            value = value.strip()
            if not value:
                raise InvalidPartError(f"{field_name}: нужна непустая строка.")
            object.__setattr__(self, field_name, value)

        # Проверка года изготовления
        current_year = date.today().year
        if type(self.year) is not int or not 1900 <= self.year <= current_year:
            raise InvalidPartError(
                f"year: нужен целый год от 1900 до {current_year}."
            )

        # Проверка типа и значения массы
        mass_error = "mass_kg: нужна положительная конечная масса в килограммах."
        if type(self.mass_kg) not in (int, float):
            raise InvalidPartError(mass_error)
        try:
            mass = float(self.mass_kg)
        except OverflowError as error:
            raise InvalidPartError(mass_error) from error
        if not 0 < mass < float("inf"):
            raise InvalidPartError(mass_error)
