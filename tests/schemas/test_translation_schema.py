import pytest

from contextlib import nullcontext as does_not_raise

from pydantic import ValidationError

from src.core.constants import (
    TRANSLATION_TEXT_MAX_LENGTH,
    TRANSLATION_TEXT_MIN_LENGTH,
)
from src.core.errors import (
    TRANSLATION_MIN_LENGTH_ERROR_MSG,
    TRANSLATION_MAX_LENGTH_ERROR_MSG,
)
from src.schemas.translation import TranslationCreate


class TestTranslationCreate:
    @pytest.mark.parametrize(
        argnames=["text", "expectation"],
        argvalues=[
            ("a" * TRANSLATION_TEXT_MIN_LENGTH, does_not_raise()),
            ("a" * TRANSLATION_TEXT_MAX_LENGTH, does_not_raise()),
            (
                "a" * (TRANSLATION_TEXT_MIN_LENGTH - 1),
                pytest.raises(
                    ValidationError,
                    match=TRANSLATION_MIN_LENGTH_ERROR_MSG,
                ),
            ),
            (
                "a" * (TRANSLATION_TEXT_MAX_LENGTH + 1),
                pytest.raises(
                    ValidationError,
                    match=TRANSLATION_MAX_LENGTH_ERROR_MSG,
                ),
            ),
        ],
    )
    def test_translation_create(self, text, expectation):
        """
        Проверяет валидацию поля text в схеме TranslationCreate.

        Параметризованный тест охватывает:
            - Корректные значения (длина в допустимом диапазоне).
            - Некорректные значения (короче минимальной длины, длиннее максимальной).
            - Граничные значения (ровно минимальная и максимальная длина).

        Ожидаемый результат:
            - Для валидных значений экземпляр TranslationCreate создаётся без ошибок.
            - Для невалидных значений выбрасывается ValidationError с соответствующим сообщением.
        """
        with expectation:
            translation = TranslationCreate(text=text)
            assert translation.text == text
