# Базовая ошибка каталога.
class CatalogError(Exception):
    pass


# Деталь не соответствует правилам каталога.
class InvalidPartError(CatalogError):
    pass


# Деталь с таким ID уже есть в каталоге.
class DuplicateIdError(CatalogError):
    pass


# Деталь с указанным ID отсутствует.
class PartNotFoundError(CatalogError):
    pass


# Версия формата JSON не поддерживается.
class UnsupportedFormatVersionError(CatalogError):
    pass


# Содержимое файла каталога повреждено.
class CorruptedFileError(CatalogError):
    pass
