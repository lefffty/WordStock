import pytest

from tests.conftest import entries_repo, session
from tests.factories.factories import (
    create_word,
    create_translation,
    create_vocabulary,
    create_entry,
)

from schemas.entries import VocabularyEntryCreate, VocabularyEntryUpdate
from core.exceptions import NotFoundError, ValidationError


def test_create_entry_is_successful(session, entries_repo):
    """
    Тест успешного создания записи (связи слово-перевод-словарь).

    Предусловия:
        - Создаются тестовые объекты: слово, перевод и словарь через фабрики.
        - Формируется объект VocabularyEntryCreate с идентификаторами этих сущностей.

    Действие:
        - Вызывается метод create() репозитория с переданными данными.

    Ожидаемый результат:
        - Возвращённый объект имеет непустой entry_id.
        - Все внешние ключи (vocabulary_id, word_id, translation_id) соответствуют переданным.
    """
    word = create_word(session)
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)
    data = VocabularyEntryCreate(
        word_id=word.word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    entry = entries_repo.create(data)

    assert entry.entry_id is not None
    assert entry.vocabulary_id == vocabulary.vocabulary_id
    assert entry.word_id == word.word_id
    assert entry.translation_id == translation.translation_id


def test_create_entry_raises_value_if_there_is_no_such_vocabulary(
    session, entries_repo
):
    """
    Тест проверяет, что при попытке создать запись (связь слово-перевод-словарь)
    с несуществующим vocabulary_id выбрасывается ValueError.

    Предусловия:
        - Созданы слово и перевод через фабрики.
        - Передаётся vocabulary_id, которого нет в базе данных.

    Действие:
        - Вызывается метод create() репозитория entries с несуществующим vocabulary_id.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что словарь с указанным id не найден.
    """
    translation = create_translation(session)
    word = create_word(session)
    vocabulary_id = 9999
    data = VocabularyEntryCreate(
        word_id=word.word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary_id,
    )
    expected_exc_msg = f"Словаря с id={vocabulary_id} не существует"

    with pytest.raises(NotFoundError, match=expected_exc_msg):
        entries_repo.create(data)


def test_create_entry_raises_value_if_there_is_no_such_word(session, entries_repo):
    """
    Тест проверяет, что при попытке создать запись с несуществующим word_id
    выбрасывается ValueError.

    Предусловия:
        - Созданы перевод и словарь через фабрики.
        - Передаётся word_id, которого нет в базе данных.

    Действие:
        - Вызывается метод create() репозитория entries с несуществующим word_id.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что слово с указанным id не найдено.
    """
    word_id = 9999
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)
    data = VocabularyEntryCreate(
        word_id=word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    expected_exc_info = f"Слова с id={word_id} не существует"

    with pytest.raises(NotFoundError, match=expected_exc_info):
        entries_repo.create(data)


def test_create_entry_raises_value_if_there_is_no_such_translation(
    session, entries_repo
):
    """
    Тест проверяет, что при попытке создать запись с несуществующим translation_id
    выбрасывается ValueError.

    Предусловия:
        - Созданы слово и словарь через фабрики.
        - Передаётся translation_id, которого нет в базе данных.

    Действие:
        - Вызывается метод create() репозитория entries с несуществующим translation_id.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что перевод с указанным id не найден.
    """
    translation_id = 9999
    word = create_word(session)
    vocabulary = create_vocabulary(session)
    data = VocabularyEntryCreate(
        word_id=word.word_id,
        translation_id=translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    expected_exc_info = f"Перевода слова с id={translation_id} не существует"

    with pytest.raises(NotFoundError, match=expected_exc_info):
        entries_repo.create(data)


def test_get_entry_by_id(session, entries_repo):
    """
    Тест получения записи по её первичному ключу.

    Предусловия:
        - Создаются слово, перевод и словарь.
        - Создаётся запись через репозиторий.

    Действие:
        - Вызывается метод get_entry_by_id() с entry_id созданной записи.

    Ожидаемый результат:
        - Возвращённая запись не равна None.
        - Её внешние ключи соответствуют исходным данным.
    """
    word = create_word(session)
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)
    data = VocabularyEntryCreate(
        word_id=word.word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    create_entry = entries_repo.create(data)

    entry = entries_repo.get_entry_by_id(create_entry.entry_id)
    assert entry is not None
    assert entry.vocabulary_id == vocabulary.vocabulary_id
    assert entry.word_id == word.word_id
    assert entry.translation_id == translation.translation_id


def test_update_entry_is_successful(session, entries_repo):
    """
    Тест проверяет успешное обновление существующей записи (связи слово-перевод-словарь).

    Предусловия:
        - В базе данных создана запись через фабрику create_entry().

    Действие:
        - Создаётся объект VocabularyEntryCreate с теми же самыми идентификаторами,
          что и у существующей записи.
        - Вызывается метод update() репозитория entries с этими данными.

    Ожидаемый результат:
        - Возвращается обновлённая запись.
        - Значения полей (word_id, translation_id, vocabulary_id) соответствуют переданным.
    """
    entry = create_entry(session)
    entry_id = entry.entry_id
    data = VocabularyEntryCreate(
        word_id=entry.word_id,
        translation_id=entry.translation_id,
        vocabulary_id=entry.vocabulary_id,
    )
    new_entry = entries_repo.update(entry_id, data)

    assert entry.word_id == new_entry.word_id
    assert entry.vocabulary_id == new_entry.vocabulary_id
    assert entry.translation_id == new_entry.translation_id


def test_update_entry_raises_value_error_if_there_is_no_such_new_word(
    session, entries_repo
):
    """
    Тест проверяет, что при попытке обновить запись, указав несуществующий word_id,
    выбрасывается ValueError.

    Предусловия:
        - В базе данных создана запись через фабрику create_entry().

    Действие:
        - Создаётся объект VocabularyEntryCreate с новым word_id (несуществующим).
        - Вызывается метод update() репозитория entries.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что слово с указанным id не найдено.
    """
    word_id = 999
    entry = create_entry(session)
    entry_id = entry.entry_id
    data = VocabularyEntryUpdate(
        word_id=word_id,
        translation_id=entry.translation_id,
        vocabulary_id=entry.vocabulary_id,
    )
    expected_exc_info = f"Слова с id={word_id} не существует"

    with pytest.raises(NotFoundError, match=expected_exc_info):
        entries_repo.update(entry_id, data)


def test_update_entry_raises_value_error_if_there_is_no_such_translation(
    session, entries_repo
):
    """
    Тест проверяет, что при попытке обновить запись, указав несуществующий translation_id,
    выбрасывается ValueError.

    Предусловия:
        - В базе данных создана запись через фабрику create_entry().

    Действие:
        - Создаётся объект VocabularyEntryCreate с новым translation_id (несуществующим).
        - Вызывается метод update() репозитория entries.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что перевод с указанным id не найден.
    """
    translation_id = 999
    entry = create_entry(session)
    entry_id = entry.entry_id
    data = VocabularyEntryCreate(
        word_id=entry.word_id,
        translation_id=translation_id,
        vocabulary_id=entry.vocabulary_id,
    )
    expected_exc_info = f"Перевода слова с id={translation_id} не существует"

    with pytest.raises(NotFoundError, match=expected_exc_info):
        entries_repo.update(entry_id, data)


def test_update_entry_raises_value_error_if_there_is_no_such_vocabulary(
    session, entries_repo
):
    """
    Тест проверяет, что при попытке обновить запись, указав несуществующий vocabulary_id,
    выбрасывается ValueError.

    Предусловия:
        - В базе данных создана запись через фабрику create_entry().

    Действие:
        - Создаётся объект VocabularyEntryCreate с новым vocabulary_id (несуществующим).
        - Вызывается метод update() репозитория entries.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что словарь с указанным id не найден.
    """
    vocabulary_id = 999
    entry = create_entry(session)
    entry_id = entry.entry_id
    data = VocabularyEntryCreate(
        word_id=entry.word_id,
        translation_id=entry.translation_id,
        vocabulary_id=vocabulary_id,
    )
    expected_exc_info = f"Словаря с id={vocabulary_id} не существует"

    with pytest.raises(NotFoundError, match=expected_exc_info):
        entries_repo.update(entry_id, data)


def test_delete_entry_is_successful(session, entries_repo):
    """
    Тест успешного удаления существующей записи.

    Предусловия:
        - Создаются слово, перевод и словарь.
        - Создаётся запись через репозиторий.

    Действие:
        - Вызывается метод delete() с entry_id созданной записи.

    Ожидаемый результат:
        - Удаление проходит без исключений (проверка через отсутствие ошибки).
        - (Желательно дополнительно проверить, что запись действительно удалена, но в текущем тесте этого нет.)
    """
    word = create_word(session)
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)
    data = VocabularyEntryCreate(
        word_id=word.word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    created_entry = entries_repo.create(data)

    entries_repo.delete(created_entry.entry_id)


def test_delete_entry_raises_value_error(session, entries_repo):
    """
    Тест выбрасывания ValueError при попытке удалить несуществующую запись.

    Предусловия:
        - Передаётся несуществующий entry_id (например, 1).

    Действие:
        - Вызывается метод delete() с этим идентификатором.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения совпадает с ожидаемым сообщением об ошибке.
    """
    entry_id = 1
    expected_error_msg = "Записи с id=1 не существует"
    with pytest.raises(NotFoundError, match=expected_error_msg):
        entries_repo.delete(entry_id)


def test_get_entries_count_returns_positive_for_vocabulary_with_entries(
    entries_repo, test_vocabulary_with_entries
):
    """
    Тест проверяет, что метод get_entries_count() возвращает корректное
    количество записей для словаря, содержащего записи.

    Предусловия:
        - В базе данных создан словарь с двумя записями (фикстура test_vocabulary_with_entries).

    Действие:
        - Вызывается метод get_entries_count() с vocabulary_id этого словаря.

    Ожидаемый результат:
        - Метод возвращает число 2, соответствующее количеству записей в словаре.
    """
    expected_count = 2

    actual_count = entries_repo.get_entries_count(
        test_vocabulary_with_entries.vocabulary_id
    )

    assert actual_count == expected_count


def test_get_entries_count_returns_zero_for_vocabulary_without_entries(
    entries_repo, test_vocabulary_without_entries
):
    """
    Тест проверяет, что метод get_entries_count() возвращает 0
    для словаря, не содержащего записей.

    Предусловия:
        - В базе данных создан словарь без записей (фикстура test_vocabulary_without_entries).

    Действие:
        - Вызывается метод get_entries_count() с vocabulary_id этого словаря.

    Ожидаемый результат:
        - Метод возвращает число 0.
    """
    expected_count = 0

    actual_count = entries_repo.get_entries_count(
        test_vocabulary_without_entries.vocabulary_id
    )

    assert actual_count == expected_count


def test_get_entry_by_components_ids_is_successful(
    entries_repo, test_vocabulary_with_entries
):
    """
    Тест успешного получения записи (связи слово-перевод-словарь) по трём идентификаторам.

    Предусловия:
        - В базе данных создан словарь с id=1 и двумя записями (фикстура test_vocabulary_with_entries).
        - Первая запись имеет word_id=1, translation_id=1, vocabulary_id=1, entry_id=1.

    Действие:
        - Вызывается метод get_entry_by_components_ids() с word_id=1, translation_id=1, vocabulary_id=1.

    Ожидаемый результат:
        - Возвращается объект записи с entry_id=1.
        - Все переданные идентификаторы соответствуют полям возвращённой записи.
    """
    vocabulary_id = 1
    word_id = 1
    translation_id = 1
    expected_entry_id = 1

    entry = entries_repo.get_entry_by_components_ids(
        word_id=word_id, translation_id=translation_id, vocabulary_id=vocabulary_id
    )

    assert entry.entry_id == expected_entry_id


def test_get_entry_by_components_ids_returns_none_if_there_is_no_such_vocabulary(
    entries_repo, test_vocabulary_with_entries
):
    """
    Тест проверяет, что метод get_entry_by_components_ids() возвращает None,
    если передан несуществующий vocabulary_id.

    Предусловия:
        - В базе данных существует словарь с id=1 и записями (фикстура test_vocabulary_with_entries).
        - Словаря с vocabulary_id=999 не существует.

    Действие:
        - Вызывается метод get_entry_by_components_ids() с vocabulary_id=999,
          word_id=1, translation_id=1 (word_id и translation_id существуют).

    Ожидаемый результат:
        - Метод возвращает None, так как запись с таким vocabulary_id не найдена.
    """
    vocabulary_id = 999
    word_id = 1
    translation_id = 1

    entry = entries_repo.get_entry_by_components_ids(
        word_id=word_id, translation_id=translation_id, vocabulary_id=vocabulary_id
    )

    assert entry is None


def test_get_entry_by_components_ids_returns_none_if_there_is_no_such_word(
    entries_repo, test_vocabulary_with_entries
):
    """
    Тест проверяет, что метод get_entry_by_components_ids() возвращает None,
    если передан несуществующий word_id.

    Предусловия:
        - В базе данных существует словарь с id=1 и записями (фикстура test_vocabulary_with_entries).
        - Слова с word_id=999 не существует.

    Действие:
        - Вызывается метод get_entry_by_components_ids() с word_id=999,
          translation_id=1, vocabulary_id=1 (translation_id и vocabulary_id существуют).

    Ожидаемый результат:
        - Метод возвращает None, так как запись с таким word_id не найдена.
    """
    vocabulary_id = 1
    word_id = 999
    translation_id = 1

    entry = entries_repo.get_entry_by_components_ids(
        word_id=word_id, translation_id=translation_id, vocabulary_id=vocabulary_id
    )

    assert entry is None


def test_get_entry_by_components_ids_returns_none_if_there_is_no_such_translation(
    entries_repo, test_vocabulary_with_entries
):
    """
    Тест проверяет, что метод get_entry_by_components_ids() возвращает None,
    если передан несуществующий translation_id.

    Предусловия:
        - В базе данных существует словарь с id=1 и записями (фикстура test_vocabulary_with_entries).
        - Перевода с translation_id=999 не существует.

    Действие:
        - Вызывается метод get_entry_by_components_ids() с translation_id=999,
          word_id=1, vocabulary_id=1 (word_id и vocabulary_id существуют).

    Ожидаемый результат:
        - Метод возвращает None, так как запись с таким translation_id не найдена.
    """
    vocabulary_id = 1
    word_id = 1
    translation_id = 999

    entry = entries_repo.get_entry_by_components_ids(
        word_id=word_id, translation_id=translation_id, vocabulary_id=vocabulary_id
    )

    assert entry is None
