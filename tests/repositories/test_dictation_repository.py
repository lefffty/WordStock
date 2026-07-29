import pytest
import re

from contextlib import nullcontext as does_not_raise

from src.models.dictation import DictationDirection
from src.schemas.dictation import DictationCreate

from src.core.exceptions import NotFoundError, ValidationError
from src.core.errors import (
    VOCAB_NOT_FOUND_ERROR_MSG,
    VOCAB_EMPTY_ERROR_MSG,
    DICTATION_INVALID_N_CORRECT_ERROR_MSG,
    DICTATION_NOT_FOUND_ERROR_MSG,
)


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "n_correct", "direction", "expectation"],
    argvalues=[
        (1, 1, DictationDirection.WORD_TO_TRANSLATION, does_not_raise()),
        (
            999,
            1,
            DictationDirection.WORD_TO_TRANSLATION,
            pytest.raises(NotFoundError, match=VOCAB_NOT_FOUND_ERROR_MSG.format(999)),
        ),
    ],
)
def test_create_dictation(
    vocabulary_id,
    n_correct,
    direction,
    expectation,
    dictation_repo,
    test_vocabulary_with_entries,
):
    """
    Проверяет создание диктанта через репозиторий DictationRepository.

    Параметризованный тест:
        - vocabulary_id = 1 (существующий словарь), n_correct = 1, направление WORD_TO_TRANSLATION.
          Ожидается успешное создание диктанта без исключений.
        - vocabulary_id = 999 (несуществующий словарь), n_correct = 1, направление WORD_TO_TRANSLATION.
          Ожидается выбрасывание исключения NotFoundError с сообщением о том, что словарь не найден.

    Предусловия:
        - В базе данных существует словарь с vocabulary_id = 1, содержащий записи (фикстура test_vocabulary_with_entries).
        - Словаря с vocabulary_id = 999 не существует.
        - Репозиторий dictation_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект DictationCreate с переданными параметрами.
        - Вызывается dictation_repo.create(data).

    Ожидаемый результат:
        - Для существующего словаря (id=1) диктант создаётся успешно (исключение не выбрасывается).
        - Для несуществующего словаря (id=999) выбрасывается NotFoundError с сообщением "Словаря с id=999 не существует".
    """
    data = DictationCreate(
        vocabulary_id=vocabulary_id,
        n_correct=n_correct,
        direction=direction,
    )

    with expectation:
        dictation_repo.create(data)


def test_create_dictation_raises_value_error_for_vocabulary_without_entries(
    test_vocabulary_without_entries,
    dictation_repo,
):
    """
    Проверяет, что при попытке создать диктант для словаря, не содержащего записей,
    выбрасывается ошибка валидации ValidationError с сообщением о том, что словарь пуст.

    Предусловия:
        - В базе данных существует словарь без записей (фикстура test_vocabulary_without_entries).
        - Репозиторий dictation_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект DictationCreate с валидными параметрами (кроме пустого словаря).
        - Вызывается dictation_repo.create(data).

    Ожидаемый результат:
        - Выбрасывается исключение ValidationError с сообщением, содержащим фразу
          "Словарь с id=1 пустой".
    """
    vocabulary_id = 1
    n_correct = 1
    direction = DictationDirection.WORD_TO_TRANSLATION

    data = DictationCreate(
        vocabulary_id=vocabulary_id,
        n_correct=n_correct,
        direction=direction,
    )

    with pytest.raises(
        ValidationError, match=VOCAB_EMPTY_ERROR_MSG.format(vocabulary_id)
    ):
        dictation_repo.create(data)


def test_create_dictation_raises_value_error_when_n_correct_is_greate_then_entries_count(
    test_vocabulary_with_entries, dictation_repo
):
    """
    Проверяет, что при попытке создать диктант с количеством правильных ответов,
    превышающим общее количество слов в словаре, выбрасывается ошибка валидации ValidationError
    с сообщением о превышении.

    Предусловия:
        - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries),
          содержащий ровно 2 записи.
        - Репозиторий dictation_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект DictationCreate с n_correct = 33, что превышает количество записей (2).
        - Вызывается dictation_repo.create(data).

    Ожидаемый результат:
        - Выбрасывается исключение ValidationError с сообщением, содержащим информацию
          о превышении: "Количество правильных ответов не должно превышать количество слов
          в словаре (сейчас: 33 > 2)".
        - Сообщение экранируется с помощью re.escape для корректного сравнения с регулярным выражением.
    """
    n_entries = 2
    vocabulary_id = 1
    n_correct = 33
    direction = DictationDirection.WORD_TO_TRANSLATION

    data = DictationCreate(
        vocabulary_id=vocabulary_id,
        n_correct=n_correct,
        direction=direction,
    )

    with pytest.raises(
        ValidationError,
        match=re.escape(
            DICTATION_INVALID_N_CORRECT_ERROR_MSG.format(n_correct, n_entries)
        ),
    ):
        dictation_repo.create(data)


@pytest.mark.parametrize(
    argnames=["dictation_id", "should_exist"],
    argvalues=[
        (1, True),
        (999, False),
    ],
)
def test_get_by_id(
    dictation_id, should_exist, dictation_repo, test_vocabulary_with_entries
):
    """
    Проверяет, что метод get_by_id репозитория DictationRepository корректно возвращает
    диктант по его идентификатору или None, если диктант не найден.

    Параметризованный тест:
        - dictation_id = 1 – существующий диктант (создаётся в фикстуре test_vocabulary_with_entries).
          Ожидается, что метод вернёт объект Dictation (не None).
        - dictation_id = 999 – несуществующий идентификатор.
          Ожидается, что метод вернёт None.

    Предусловия:
        - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries), для которого в фикстуре созданы диктанты.
        - Один из диктантов имеет dictation_id = 1.
        - Репозиторий dictation_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается dictation_repo.get_by_id(dictation_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для dictation_id = 1 возвращается объект Dictation (не None).
        - Для dictation_id = 999 возвращается None.
        - Проверка выполняется через оператор `is`, что гарантирует сравнение ссылок на объект.
    """
    found = dictation_repo.get_by_id(dictation_id)

    if should_exist:
        assert found is not None
    else:
        assert found is None


@pytest.mark.parametrize(
    argnames=["dictation_id", "expectation"],
    argvalues=[
        (1, does_not_raise()),
        (
            999,
            pytest.raises(
                NotFoundError, match=DICTATION_NOT_FOUND_ERROR_MSG.format(999)
            ),
        ),
    ],
)
def test_delete_dictation(
    dictation_id, expectation, dictation_repo, test_vocabulary_with_entries
):
    """
    Проверяет удаление диктанта через репозиторий DictationRepository.

    Параметризованный тест:
        - dictation_id = 1 – существующий диктант.
          Ожидается успешное удаление без исключений.
        - dictation_id = 999 – несуществующий диктант.
          Ожидается выбрасывание исключения NotFoundError с сообщением о том, что диктант не найден.

    Предусловия:
        - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries), для которого создан диктант с dictation_id = 1.
        - Репозиторий dictation_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается dictation_repo.delete(dictation_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для существующего диктанта удаление проходит успешно (исключение не выбрасывается).
        - Для несуществующего диктанта выбрасывается NotFoundError с сообщением, содержащим указание на отсутствие диктанта.
    """
    with expectation:
        dictation_repo.delete(dictation_id)
