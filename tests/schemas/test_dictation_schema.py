import pytest

from pydantic import ValidationError

from contextlib import nullcontext as does_not_raise

from src.models.dictation import DictationDirection
from src.schemas.dictation import DictationCreate


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "n_correct", "direction", "expectation"],
    argvalues=[
        (1, 1, DictationDirection.WORD_TO_TRANSLATION.value, does_not_raise()),
        (
            1,
            -1,
            DictationDirection.WORD_TO_TRANSLATION.value,
            pytest.raises(ValidationError),
        ),
    ],
)
def test_create_dictation_schema(vocabulary_id, n_correct, direction, expectation):
    """
    Проверяет валидацию полей схемы DictationCreate.

    Параметризованный тест охватывает:
        - Успешное создание экземпляра при валидных значениях (n_correct >= 0).
        - Ошибку валидации при передаче отрицательного значения n_correct.

    Предусловия:
        - Используется схема DictationCreate с полями vocabulary_id, n_correct, direction.

    Действие:
        - Создаётся экземпляр DictationCreate с переданными значениями.

    Ожидаемый результат:
        - При валидных данных экземпляр создаётся без ошибок.
        - При отрицательном n_correct выбрасывается ValidationError.
    """
    with expectation:
        DictationCreate(
            vocabulary_id=vocabulary_id, n_correct=n_correct, direction=direction
        )
