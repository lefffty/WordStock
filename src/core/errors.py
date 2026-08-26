from .constants import (
    TranslationConsts,
    WordConsts,
    VocabConsts,
    DictationConsts
)


class VocabularyErrors:
    NOT_FOUND_ERROR_MSG = "Словаря с id={} не существует"
    EMPTY_ERROR_MSG = "Словарь с id={} пустой"
    NOT_UNIQUE_NAME_ERROR = "Словарь с таким названием(<{}>) уже существует"
    MIN_LENGTH_ERROR_MSG = (
        f"Длина словаря не должна быть меньше {VocabConsts.NAME_MIN_LENGTH} симв."
    )
    MAX_LENGTH_ERROR_MSG = (
        f"Длина словаря не должна быть меньше {VocabConsts.NAME_MAX_LENGTH} симв."
    )
    ID_MIN_VALUE_ERROR_MSG = (
        f"Идентификатор словаря должен быть больше или равен {VocabConsts.ID_MIN_VALUE}"
    )


class DictationErrors:
    NOT_FOUND_ERROR_MSG = "Диктанта с id={} не существует"
    N_CORRECT_NEGATIVE_MSG = (
        f"Количество правильных ответов не должно быть меньше {DictationConsts.N_CORRECT_DEFAULT}"
    )
    INVALID_N_CORRECT_ERROR_MSG = "Количество правильных ответов не должно превышать количество слов в словаре (сейчас: {} > {})"
    INVALID_ID_VALUE_ERROR_MSG = (
        f"Идентификатор диктанта должен быть больше или равен {DictationConsts.ID_MIN_VALUE}"
    )


class WordErrors:
    TEXT_UNIQUE_ERROR_MSG = "Слово с текстом '{}' уже существует."
    NOT_FOUND_ERROR_MSG = "Слова с id={} не существует"
    MIN_LENGTH_ERROR_MSG = (
        f"Длина слова не должна быть меньше {WordConsts.TEXT_MIN_LENGTH} симв."
    )
    MAX_LENGTH_ERROR_MSG = (
        f"Длина слова не должна быть больше {WordConsts.TEXT_MAX_LENGTH} симв."
    )
    ID_MIN_VALUE_ERROR_MSG = (
        f"Идентификатор слова должен быть больше или равен {WordConsts.ID_MIN_VALUE}"
    )


class TranslationErrors:
    TEXT_UNIQUE_ERROR_MSG = "Перевод с текстом '{}' уже существует."
    NOT_FOUND_ERROR_MSG = "Перевода слова с id={} не существует"
    MAX_LENGTH_ERROR_MSG = (
        f"Длина перевода слова не должна быть меньше {TranslationConsts.TEXT_MIN_LENGTH} симв."
    )
    MIN_LENGTH_ERROR_MSG = (
        f"Длина перевода слова не должна быть больше {TranslationConsts.TEXT_MAX_LENGTH} симв."
    )
    ID_MIN_VALUE_ERROR_MSG = f"Идентификатор перевода слова должен быть больше или равен {TranslationConsts.ID_MIN_VALUE}"


class EntryErrors:
    NOT_FOUND_ERROR_MSG = "Записи с id={} не существует"


class FileErrors:
    INVALID_FILE_FORMAT_ERROR_MSG = (
        "Неподдерживаемый формат файла: {} (поддерживаемые форматы: {})"
    )
    EMPTY_FILE_ERROR_MSG = "Файл пуст"


class JSONErrors:
    INCORRECT_FILE_ERROR_MSG = "Некорректный JSON"
    EXPECTED_ARRAY_OF_OBJECTS_ERROR_MSG = "Ожидается массив объектов"
    OBJECT_IS_NOT_DICT_ERROR_MSG = "Каждый элемент должен быть словарём"
    DICT_STRUCTURE_ERROR_MSG = (
        "Каждый объект должен содержать поля 'word' и 'translation'"
    )


class CSVErrors:
    WORD_COLUMN_IS_ABSENT_ERROR_MSG = "CSV должен содержать колонку 'word'"
    TRANSLATION_COLUMN_IS_ABSENT_ERROR_MSG = (
        "CSV должен содержать колонку 'translation'"
    )
    NONE_WORD_VALUE_ERROR_MSG = "В строке отсутствует слово"
    NONE_TRANSLATION_VALUE_ERROR_MSG = "В строке отсутствует перевод"
