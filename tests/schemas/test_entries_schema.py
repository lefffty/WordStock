import pytest

from contextlib import nullcontext as does_not_raise

from pydantic import ValidationError

from src.schemas.entries import VocabularyEntryCreate, VocabularyEntryUpdate

from src.core.errors import (
    WORD_ID_MIN_VALUE_ERROR_MSG,
    TRANSLATION_ID_MIN_VALUE_ERROR_MSG,
    VOCAB_MIN_ID_VALUE_ERROR_MSG,
)


@pytest.mark.parametrize(
    argnames=["_cls", "word_id", "translation_id", "vocabulary_id", "expectation"],
    argvalues=[
        (VocabularyEntryCreate, 1, 1, 1, does_not_raise()),
        (
            VocabularyEntryCreate,
            0,
            1,
            1,
            pytest.raises(
                ValidationError,
                match=WORD_ID_MIN_VALUE_ERROR_MSG,
            ),
        ),
        (
            VocabularyEntryCreate,
            1,
            0,
            1,
            pytest.raises(
                ValidationError,
                match=TRANSLATION_ID_MIN_VALUE_ERROR_MSG,
            ),
        ),
        (
            VocabularyEntryCreate,
            1,
            1,
            0,
            pytest.raises(
                ValidationError,
                match=VOCAB_MIN_ID_VALUE_ERROR_MSG,
            ),
        ),
        (VocabularyEntryUpdate, 1, 1, 1, does_not_raise()),
        (
            VocabularyEntryUpdate,
            0,
            1,
            1,
            pytest.raises(
                ValidationError,
                match=WORD_ID_MIN_VALUE_ERROR_MSG,
            ),
        ),
        (
            VocabularyEntryUpdate,
            1,
            0,
            1,
            pytest.raises(
                ValidationError,
                match=TRANSLATION_ID_MIN_VALUE_ERROR_MSG,
            ),
        ),
        (
            VocabularyEntryUpdate,
            1,
            1,
            0,
            pytest.raises(
                ValidationError,
                match=VOCAB_MIN_ID_VALUE_ERROR_MSG,
            ),
        ),
    ],
)
def test_vocabulary_entry_schemas(
    _cls, word_id, translation_id, vocabulary_id, expectation
):
    """
    Проверяет валидацию полей схем VocabularyEntryCreate и VocabularyEntryUpdate.

    Параметризованный тест охватывает:
        - Успешное создание экземпляра при валидных значениях (все поля >= 1).
        - Ошибку валидации при передаче нулевого или отрицательного значения для каждого из полей:
            - word_id
            - translation_id
            - vocabulary_id

    Предусловия:
        - Для каждой пары параметров используется либо VocabularyEntryCreate, либо VocabularyEntryUpdate.
        - Ожидание (does_not_raise() или pytest.raises) определяет, должна ли валидация пройти или выбросить исключение.

    Действие:
        - Создаётся экземпляр соответствующей схемы с переданными значениями.

    Ожидаемый результат:
        - При валидных данных экземпляр создаётся без ошибок.
        - При невалидных данных выбрасывается ValidationError с сообщением, соответствующим переданному регулярному выражению.
    """
    with expectation:
        _cls(
            word_id=word_id,
            translation_id=translation_id,
            vocabulary_id=vocabulary_id,
        )
