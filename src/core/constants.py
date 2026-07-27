VOCAB_NAME_MIN_LENGTH = 1
VOCAB_NAME_MAX_LENGTH = 100
WORD_TEXT_MIN_LENGTH = 1
WORD_TEXT_MAX_LENGTH = 100
TRANSLATION_TEXT_MIN_LENGTH = 2
TRANSLATION_TEXT_MAX_LENGTH = 100
DICTATION_N_CORRECT_DEFAULT = 0
WORD_MIN_LENGTH_ERROR_MSG = (
    f"Длина слова не должна быть меньше {TRANSLATION_TEXT_MIN_LENGTH} симв."
)
WORD_MAX_LENGTH_ERROR_MSG = (
    f"Длина слова не должна быть больше {TRANSLATION_TEXT_MAX_LENGTH} симв."
)
TRANSLATION_MAX_LENGTH_ERROR_MSG = (
    f"Длина перевода слова не должна быть меньше {TRANSLATION_TEXT_MIN_LENGTH} симв."
)
TRANSLATION_MIN_LENGTH_ERROR_MSG = (
    f"Длина перевода слова не должна быть больше {TRANSLATION_TEXT_MAX_LENGTH} симв."
)
VOCAB_MIN_LENGTH_ERROR_MSG = (
    f"Длина словаря не должна быть меньше {VOCAB_NAME_MIN_LENGTH} симв."
)
VOCAB_MAX_LENGTH_ERROR_MSG = (
    f"Длина словаря не должна быть меньше {VOCAB_NAME_MAX_LENGTH} симв."
)
