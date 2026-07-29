import pytest

from pydantic import ValidationError

from contextlib import nullcontext as does_not_raise

from src.core.constants import (
    WORD_TEXT_MIN_LENGTH,
    WORD_TEXT_MAX_LENGTH,
)
from src.core.errors import WORD_MIN_LENGTH_ERROR_MSG, WORD_MAX_LENGTH_ERROR_MSG
from src.schemas.word import WordCreate


class TestWordCreate:
    @pytest.mark.parametrize(
        argnames=["text", "expectation"],
        argvalues=[
            ("a" * WORD_TEXT_MIN_LENGTH, does_not_raise()),
            ("a" * WORD_TEXT_MAX_LENGTH, does_not_raise()),
            (
                "a" * (WORD_TEXT_MIN_LENGTH - 1),
                pytest.raises(
                    ValidationError,
                    match=WORD_MIN_LENGTH_ERROR_MSG,
                ),
            ),
            (
                "a" * (WORD_TEXT_MAX_LENGTH + 1),
                pytest.raises(
                    ValidationError,
                    match=WORD_MAX_LENGTH_ERROR_MSG,
                ),
            ),
        ],
    )
    def test_word_create(self, text, expectation):
        """
        Проверяет валидацию поля text в схеме WordCreate.

        Параметризованный тест охватывает:
            - Корректные значения (длина в допустимом диапазоне).
            - Некорректные значения (короче минимальной длины, длиннее максимальной).
            - Граничные значения (ровно минимальная и максимальная длина).

        Ожидаемый результат:
            - Для валидных значений экземпляр WordCreate создаётся без ошибок.
            - Для невалидных значений выбрасывается ValidationError с соответствующим сообщением.
        """
        with expectation:
            word = WordCreate(text=text)
            assert word.text == text
