import pytest

from tests.conftest import entries_repo, session
from tests.factories.factories import (
    create_word,
    create_translation,
    create_vocabulary,
)

from schemas.entries import VocabularyEntryCreate


def test_create_entry(session, entries_repo):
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


def test_read_entry(session, entries_repo):
    """
    Тест получения всех записей для конкретного словаря.

    Предусловия:
        - Создаются слово, перевод и словарь.
        - Создаётся одна запись (связка) через репозиторий.

    Действие:
        - Вызывается метод read() с vocabulary_id созданного словаря.

    Ожидаемый результат:
        - Возвращённый список содержит ровно одну запись.
    """
    word = create_word(session)
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)
    data = VocabularyEntryCreate(
        word_id=word.word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    entries_repo.create(data)
    entries = entries_repo.read(vocabulary.vocabulary_id)

    assert len(entries) == 1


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
    with pytest.raises(ValueError) as ve:
        entries_repo.delete(entry_id)

    assert ve.type == ValueError
    assert ve.value.args[0] == expected_error_msg
