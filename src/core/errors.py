from .constants import (
    TRANSLATION_TEXT_MAX_LENGTH,
    TRANSLATION_TEXT_MIN_LENGTH,
    TRANSLATION_ID_MIN_VALUE,
    WORD_TEXT_MAX_LENGTH,
    WORD_TEXT_MIN_LENGTH,
    WORD_ID_MIN_VALUE,
    VOCAB_NAME_MAX_LENGTH,
    VOCAB_NAME_MIN_LENGTH,
    VOCAB_ID_MIN_VALUE,
    DICTATION_N_CORRECT_DEFAULT,
    DICTATION_ID_MIN_VALUE,
)

# Vocabulary errors
VOCAB_NOT_FOUND_ERROR_MSG = "Словаря с id={} не существует"
VOCAB_EMPTY_ERROR_MSG = "Словарь с id={} пустой"
VOCAB_NOT_UNIQUE_NAME_ERROR = "Словарь с таким названием(<{}>) уже существует"
VOCAB_MIN_LENGTH_ERROR_MSG = (
    f"Длина словаря не должна быть меньше {VOCAB_NAME_MIN_LENGTH} симв."
)
VOCAB_MAX_LENGTH_ERROR_MSG = (
    f"Длина словаря не должна быть меньше {VOCAB_NAME_MAX_LENGTH} симв."
)
VOCAB_MIN_ID_VALUE_ERROR_MSG = (
    f"Идентификатор словаря должен быть больше или равен {VOCAB_ID_MIN_VALUE}"
)

# Dictation errors
DICTATION_NOT_FOUND_ERROR_MSG = "Диктанта с id={} не существует"
DICTATION_N_CORRECT_NEGATIVE_MSG = (
    f"Количество правильных ответов не должно быть меньше {DICTATION_N_CORRECT_DEFAULT}"
)
DICTATION_INVALID_N_CORRECT_ERROR_MSG = "Количество правильных ответов не должно превышать количество слов в словаре (сейчас: {} > {})"
DICTATION_INVALID_ID_VALUE_ERROR_MSG = (
    f"Идентификатор диктанта должен быть больше или равен {DICTATION_ID_MIN_VALUE}"
)

# Word errors
WORD_TEXT_UNIQUE_ERROR_MSG = "Слово с текстом '{}' уже существует."
WORD_NOT_FOUND_ERROR_MSG = "Слова с id={} не существует"
WORD_MIN_LENGTH_ERROR_MSG = (
    f"Длина слова не должна быть меньше {WORD_TEXT_MIN_LENGTH} симв."
)
WORD_MAX_LENGTH_ERROR_MSG = (
    f"Длина слова не должна быть больше {WORD_TEXT_MAX_LENGTH} симв."
)
WORD_ID_MIN_VALUE_ERROR_MSG = (
    f"Идентификатор слова должен быть больше или равен {WORD_ID_MIN_VALUE}"
)

# Translation errors
TRANSLATION_TEXT_UNIQUE_ERROR_MSG = "Перевод с текстом '{}' уже существует."
TRANSLATION_NOT_FOUND_ERROR_MSG = "Перевода слова с id={} не существует"
TRANSLATION_MAX_LENGTH_ERROR_MSG = (
    f"Длина перевода слова не должна быть меньше {TRANSLATION_TEXT_MIN_LENGTH} симв."
)
TRANSLATION_MIN_LENGTH_ERROR_MSG = (
    f"Длина перевода слова не должна быть больше {TRANSLATION_TEXT_MAX_LENGTH} симв."
)
TRANSLATION_ID_MIN_VALUE_ERROR_MSG = f"Идентификатор перевода слова должен быть больше или равен {TRANSLATION_ID_MIN_VALUE}"


# Entry errors
ENTRY_NOT_FOUND_ERROR_MSG = "Записи с id={} не существует"

# Files errors
INVALID_FILE_FORMAT_ERROR_MSG = (
    "Неподдерживаемый формат файла: {} (поддерживаемые форматы: {})"
)
EMPTY_FILE_ERROR_MSG = "Файл пуст"

# JSON Files errors
JSON_INCORRECT_FILE_ERROR_MSG = "Некорректный JSON"
JSON_EXPECTED_ARRAY_OF_OBJECTS_ERROR_MSG = "Ожидается массив объектов"
JSON_OBJECT_IS_NOT_DICT_ERROR_MSG = "Каждый элемент должен быть словарём"
JSON_DICT_STRUCTURE_ERROR_MSG = (
    "Каждый объект должен содержать поля 'word' и 'translation'"
)

# CSV Files errors
CSV_WORD_COLUMN_IS_ABSENT_ERROR_MSG = "CSV должен содержать колонку 'word'"
CSV_TRANSLATION_COLUMN_IS_ABSENT_ERROR_MSG = (
    "CSV должен содержать колонку 'translation'"
)
CSV_NONE_WORD_VALUE_ERROR_MSG = "В строке отсутствует слово"
CSV_NONE_TRANSLATION_VALUE_ERROR_MSG = "В строке отсутствует перевод"
