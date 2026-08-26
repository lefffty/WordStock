import pytest

from contextlib import nullcontext as does_not_raise

from pydantic import ValidationError

from src.core.constants import TranslationConsts
from src.core.errors import TranslationErrors
from src.schemas.translation import TranslationCreate


class TestTranslationCreate:
    @pytest.mark.parametrize(
        argnames=["text", "expectation"],
        argvalues=[
            ("a" * TranslationConsts.TEXT_MIN_LENGTH, does_not_raise()),
            ("a" * TranslationConsts.TEXT_MAX_LENGTH, does_not_raise()),
            (
                "a" * (TranslationConsts.TEXT_MIN_LENGTH - 1),
                pytest.raises(
                    ValidationError,
                    match=TranslationErrors.MIN_LENGTH_ERROR_MSG,
                ),
            ),
            (
                "a" * (TranslationConsts.TEXT_MAX_LENGTH + 1),
                pytest.raises(
                    ValidationError,
                    match=TranslationErrors.MAX_LENGTH_ERROR_MSG,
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
