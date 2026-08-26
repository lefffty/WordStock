from enum import IntEnum


class VocabConsts(IntEnum):
    NAME_MIN_LENGTH = 1
    NAME_MAX_LENGTH = 100
    ID_MIN_VALUE = 1


class WordConsts(IntEnum):
    TEXT_MIN_LENGTH = 1
    TEXT_MAX_LENGTH = 100
    ID_MIN_VALUE = 1


class TranslationConsts(IntEnum):
    TEXT_MIN_LENGTH = 2
    TEXT_MAX_LENGTH = 100
    ID_MIN_VALUE = 1


class DictationConsts(IntEnum):
    N_CORRECT_DEFAULT = 0
    ID_MIN_VALUE = 1


SUPPORTED_FILE_FORMATS = [
    "json",
    "csv",
]
SUPPORTED_FILE_FORMATS_STRING = ", ".join(SUPPORTED_FILE_FORMATS)
