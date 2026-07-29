class NotFoundError(ValueError):
    """Базовое исключение для случаев, когда запрашиваемая сущность не найдена в базе данных."""


class DictationNotFoundError(NotFoundError):
    """Исключение выбрасывается, когда диктант с указанным ID не существует."""


class WordNotFoundError(NotFoundError):
    """Исключение выбрасывается, когда слово с указанным ID не существует."""


class TranslationNotFoundError(NotFoundError):
    """Исключение выбрасывается, когда перевод с указанным ID не существует."""


class EntryNotFoundError(NotFoundError):
    """Исключение выбрасывается, когда запись (связь слово-перевод-словарь) с указанным ID не существует."""


class VocabularyNotFoundError(NotFoundError):
    """Исключение выбрасывается, когда словарь с указанным ID не существует."""


class ValidationError(ValueError):
    """Базовое исключение для ошибок валидации бизнес-логики (нарушение ограничений, некорректные данные)."""


class VocabularyNameNotUniqueError(ValidationError):
    """Исключение выбрасывается при попытке создать словарь с именем, которое уже занято."""


class EmptyVocabularyError(ValidationError):
    """Исключение выбрасывается при попытке создать диктант для словаря, не содержащего ни одной записи (слов)."""


class InvalidNCorrectError(ValidationError):
    """Исключение выбрасывается, когда значение n_correct превышает общее количество слов в словаре."""


class UniqueConstraintError(Exception):
    """Выбрасывается при нарушении уникальности поля или комбинации полей."""


class WordTextUniqueConstraintError(UniqueConstraintError):
    """Выбрасывается при нарушении уникальности поля "text" в таблице "Word"."""


class TranslationTextUniqueConstraintError(UniqueConstraintError):
    """Выбрасывается при нарушении уникальности поля "text" в таблице "Translation"."""


class InvalidFileFormat(ValidationError):
    """Выбрасывается, когда указан неправильный формат файла"""
