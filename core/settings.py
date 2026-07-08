import os
from dotenv import load_dotenv


class Settings:
    load_dotenv()
    DATABASE_URI = os.environ.get("DATABASE_URI")
    TEST_DATABASE_URI = os.environ.get("TEST_DATABASE_URI")

    VOCABULARY_NAME_MIN_LENGTH = 1
    VOCABULARY_NAME_MAX_LENGTH = 100
    WORD_TEXT_MIN_LENGTH = 1
    WORD_TEXT_MAX_LENGTH = 100
    TRANSLATION_TEXT_MIN_LENGTH = 2
    TRANSLATION_TEXT_MAX_LENGTH = 100
    DICTATION_N_CORRECT_DEFAULT = 0


settings = Settings()
