import pytest

from contextlib import nullcontext as does_not_raise

from src.schemas.entries import VocabularyEntryCreate, VocabularyEntryUpdate

from src.core.exceptions import NotFoundError
from src.core.errors import (
    VocabularyErrors,
    WordErrors,
    TranslationErrors,
    EntryErrors
)


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "word_id", "translation_id", "expectation"],
    argvalues=[
        (1, 1, 2, does_not_raise()),
        (
            999,
            1,
            2,
            pytest.raises(NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
        (
            1,
            999,
            2,
            pytest.raises(NotFoundError, match=WordErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
        (
            1,
            2,
            999,
            pytest.raises(
                NotFoundError, match=TranslationErrors.NOT_FOUND_ERROR_MSG.format(999)
            ),
        ),
    ],
)
def test_create_entry(
    vocabulary_id,
    word_id,
    translation_id,
    expectation,
    entries_repo,
    test_vocabulary_with_entries,
):
    """
    Проверяет создание записи в словаре (связи слово-перевод) через репозиторий VocabularyEntriesRepository.

    Параметризованный тест:
        - Успешное создание: vocabulary_id=1, word_id=1, translation_id=2 (все объекты существуют).
        - Ошибка NotFoundError при несуществующем словаре (vocabulary_id=999).
        - Ошибка NotFoundError при несуществующем слове (word_id=999).
        - Ошибка NotFoundError при несуществующем переводе (translation_id=999).

    Предусловия:
        - В базе данных существует словарь с id=1, содержащий записи (фикстура test_vocabulary_with_entries).
        - В этом словаре уже есть запись с word_id=1 и translation_id=1.
        - Репозиторий entries_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект VocabularyEntryCreate с переданными идентификаторами.
        - Вызывается entries_repo.create(data).

    Ожидаемый результат:
        - При валидных ID запись создаётся без ошибок (does_not_raise()).
        - При невалидном ID любого из трёх объектов выбрасывается NotFoundError с соответствующим сообщением.
    """
    data = VocabularyEntryCreate(
        word_id=word_id,
        translation_id=translation_id,
        vocabulary_id=vocabulary_id,
    )

    with expectation:
        entries_repo.create(data)


@pytest.mark.parametrize(
    argnames=["entry_id", "should_exist"],
    argvalues=[
        (1, True),
        (999, False),
    ],
)
def test_get_entry_by_id(
    entry_id, should_exist, entries_repo, test_vocabulary_with_entries
):
    """
    Проверяет получение записи (связи слово-перевод-словарь) по её идентификатору
    через репозиторий VocabularyEntriesRepository.

    Параметризованный тест:
        - entry_id = 1 – существующая запись (создаётся в фикстуре test_vocabulary_with_entries).
          Ожидается, что метод вернёт объект записи (не None).
        - entry_id = 999 – несуществующий идентификатор.
          Ожидается, что метод вернёт None.

    Предусловия:
        - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries).
        - В этом словаре создана запись с entry_id = 1 (word_id=1, translation_id=1, vocabulary_id=1).
        - Репозиторий entries_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается entries_repo.get_entry_by_id(entry_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для entry_id = 1 возвращается объект VocabularyEntry (не None).
        - Для entry_id = 999 возвращается None.
    """
    entry = entries_repo.get_entry_by_id(entry_id)

    if should_exist:
        assert entry is not None
    else:
        assert entry is None


@pytest.mark.parametrize(
    argnames=["entry_id", "vocabulary_id", "word_id", "translation_id", "expectation"],
    argvalues=[
        (1, 1, 1, 2, does_not_raise()),
        (
            999,
            1,
            1,
            2,
            pytest.raises(NotFoundError, match=EntryErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
        (
            1,
            1,
            999,
            2,
            pytest.raises(NotFoundError, match=WordErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
        (
            1,
            1,
            1,
            999,
            pytest.raises(
                NotFoundError, match=TranslationErrors.NOT_FOUND_ERROR_MSG.format(999)
            ),
        ),
        (
            1,
            999,
            1,
            2,
            pytest.raises(NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
    ],
)
def test_update_entry(
    entry_id,
    vocabulary_id,
    word_id,
    translation_id,
    expectation,
    entries_repo,
    test_vocabulary_with_entries,
):
    """
    Проверяет обновление существующей записи в словаре через репозиторий VocabularyEntriesRepository.

    Параметризованный тест:
        - Успешное обновление: entry_id=1, vocabulary_id=1, word_id=1, translation_id=2 (все ID валидны).
        - Ошибок NotFoundError при несуществующей записи (entry_id=999).
        - Ошибка NotFoundError при несуществующем слове (word_id=999).
        - Ошибка NotFoundError при несуществующем переводе (translation_id=999).
        - Ошибка NotFoundError при несуществующем словаре (vocabulary_id=999).

    Предусловия:
        - В базе данных существует словарь с id=1, содержащий записи (фикстура test_vocabulary_with_entries).
        - В этом словаре есть запись с entry_id=1 (word_id=1, translation_id=1).
        - Репозиторий entries_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект VocabularyEntryUpdate с переданными идентификаторами.
        - Вызывается entries_repo.update(entry_id, data).

    Ожидаемый результат:
        - При валидных ID запись обновляется без ошибок (does_not_raise()).
        - При невалидном ID любого из трёх объектов выбрасывается NotFoundError с соответствующим сообщением.
    """
    data = VocabularyEntryUpdate(
        word_id=word_id,
        translation_id=translation_id,
        vocabulary_id=vocabulary_id,
    )

    with expectation:
        entries_repo.update(entry_id, data)


@pytest.mark.parametrize(
    argnames=["entry_id", "expectation"],
    argvalues=[
        (1, does_not_raise()),
        (
            999,
            pytest.raises(NotFoundError, match=EntryErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
    ],
)
def test_delete_entry(
    entry_id, expectation, entries_repo, test_vocabulary_with_entries
):
    """
    Проверяет удаление записи из словаря через репозиторий VocabularyEntriesRepository.

    Параметризованный тест:
        - Успешное удаление: entry_id=1 (существующая запись).
        - Ошибка NotFoundError при несуществующем entry_id=999.

    Предусловия:
        - В базе данных существует словарь с id=1, содержащий записи (фикстура test_vocabulary_with_entries).
        - В этом словаре есть запись с entry_id=1.
        - Репозиторий entries_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается entries_repo.delete(entry_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для существующей записи удаление проходит без ошибок (does_not_raise()).
        - Для несуществующей записи выбрасывается NotFoundError с сообщением о том, что запись не найдена.
    """
    with expectation:
        entries_repo.delete(entry_id)


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "expected_count"],
    argvalues=[
        (1, 2),
        (2, 0),
        (3, 0),
    ],
)
def test_get_entries_count(
    vocabulary_id,
    expected_count,
    test_vocabulary_with_entries,
    test_vocabulary_without_entries,
    entries_repo,
):
    """
    Тест проверяет, что метод get_entries_count() возвращает корректное
    количество записей для словаря, содержащего записи.

    Предусловия:
        - В базе данных созданы два словаря: в одном с id=1 две записи, в другом с id=2 - ноль

    Действие:
        - Вызывается метод get_entries() с id созданных словарей и с id несуществующего словаря

    Ожидаемый результат:
        - Для vocabulary_id = 1 метод возвращает число 2, так как в словаре с id=1 две записи
        - Для vocabulary_id = 2 метод возвращает число 0
        - Для vocabulary_id = 3 метод также возвращает число 0
    """
    actual_count = entries_repo.get_entries_count(vocabulary_id)

    assert actual_count == expected_count


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "word_id", "translation_id", "should_exist"],
    argvalues=[
        (1, 1, 1, True),
        (999, 1, 1, False),
        (1, 999, 1, False),
        (1, 1, 999, False),
    ],
)
def test_get_entry_by_components_ids(
    vocabulary_id,
    word_id,
    translation_id,
    should_exist,
    entries_repo,
    test_vocabulary_with_entries,
):
    """
    Проверяет поиск записи в словаре по трём идентификаторам (слово, перевод, словарь)
    через репозиторий VocabularyEntriesRepository.

    Параметризованный тест:
        - Успешный поиск: vocabulary_id=1, word_id=1, translation_id=1 — запись существует (should_exist=True).
        - Поиск с несуществующим словарём (vocabulary_id=999) — запись не найдена (should_exist=False).
        - Поиск с несуществующим словом (word_id=999) — запись не найдена (should_exist=False).
        - Поиск с несуществующим переводом (translation_id=999) — запись не найдена (should_exist=False).

    Предусловия:
        - В базе данных существует словарь с id=1, содержащий записи (фикстура test_vocabulary_with_entries).
        - В этом словаре есть запись с word_id=1, translation_id=1, vocabulary_id=1 (entry_id=1).
        - Репозиторий entries_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается entries_repo.get_entry_by_components_ids(word_id, translation_id, vocabulary_id).

    Ожидаемый результат:
        - Если все три ID соответствуют существующей записи, возвращается объект записи (не None).
        - Если хотя бы один ID не существует, возвращается None.
    """
    entry = entries_repo.get_entry_by_components_ids(
        word_id=word_id, translation_id=translation_id, vocabulary_id=vocabulary_id
    )

    if should_exist:
        assert entry is not None
    else:
        assert entry is None
