from aviation_catalog.catalog import AircraftCatalog
from aviation_catalog.models import AircraftPart


def make_parts() -> tuple[AircraftPart, ...]:
    return (
        AircraftPart("AP-001", "Лопатка турбины", "Двигатель", 2024, "Альфа", 0.85),
        AircraftPart("AP-002", "Корпус насоса", "Гидросистема", 2023, "Бета", 2.4),
        AircraftPart("AP-003", "Диск компрессора", "Двигатель", 2025, "Альфа", 5.7),
    )


def make_catalog(parts: tuple[AircraftPart, ...]) -> AircraftCatalog:
    catalog = AircraftCatalog()
    for part in parts:
        catalog.add(part)
    return catalog
