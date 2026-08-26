import pytest

from pydantic import ValidationError

from contextlib import nullcontext as does_not_raise

from src.schemas.word import WordCreate
from src.core.constants import WordConsts
from src.core.errors import WordErrors


class TestWordCreate:
    @pytest.mark.parametrize(
        argnames=["text", "expectation"],
        argvalues=[
            ("a" * WordConsts.TEXT_MIN_LENGTH, does_not_raise()),
            ("a" * WordConsts.TEXT_MAX_LENGTH, does_not_raise()),
            (
                "a" * (WordConsts.TEXT_MIN_LENGTH - 1),
                pytest.raises(
                    ValidationError,
                    match=WordErrors.MIN_LENGTH_ERROR_MSG,
                ),
            ),
            (
                "a" * (WordConsts.TEXT_MAX_LENGTH + 1),
                pytest.raises(
                    ValidationError,
                    match=WordErrors.MAX_LENGTH_ERROR_MSG,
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
