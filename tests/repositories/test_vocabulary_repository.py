import pytest

from tests.conftest import vocabulary_repo

from schemas.vocabulary import VocabularyCreate

from models.dictation import Dictation
from models.entries import VocabularyEntry
from models.translation import Translation
from models.word import Word
from models.vocabulary import Vocabulary


def test_create_vocabulary_with_new_name(vocabulary_repo):
    """
    Тест успешного создания нового словаря с уникальным именем.

    Предусловия:
        - Подготовлены данные для создания словаря с новым, ещё не существующим именем.

    Действие:
        - Вызывается метод create() репозитория с переданными данными.

    Ожидаемый результат:
        - Созданный объект имеет непустой vocabulary_id.
        - Поле name соответствует переданному значению.
    """
    name = "Test vocabulary"
    data = VocabularyCreate(name=name)
    vocabulary = vocabulary_repo.create(data)

    assert vocabulary is not None
    assert isinstance(vocabulary, Vocabulary)
    assert vocabulary.vocabulary_id is not None
    assert vocabulary.name == name


def test_create_vocabulary_with_existing_name_raises_value_error(vocabulary_repo):
    """
    Тест выбрасывания ValueError при попытке создать словарь с уже существующим именем.

    Предусловия:
        - В базе данных уже создан словарь с определённым именем.

    Действие:
         - Повторно вызывается метод create() с теми же данными (такое же имя).

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что словарь с таким названием уже существует.
    """
    name = "Test vocabulary"
    data = VocabularyCreate(name=name)
    vocabulary_repo.create(data)
    expected_error_msg = "Словарь с таким названием(<Test vocabulary>) уже существует"

    with pytest.raises(ValueError) as ve:
        vocabulary_repo.create(data)

    assert ve.type == ValueError
    assert ve.value.args[0] == expected_error_msg


def test_get_by_id(vocabulary_repo):
    """
    Тест получения словаря по его идентификатору.

    Предусловия:
        - В базе данных создан словарь с известным vocabulary_id.

    Действие:
        - Вызывается метод get_by_id() репозитория с этим идентификатором.

    Ожидаемый результат:
        - Найденный объект не равен None.
        - Его vocabulary_id совпадает с идентификатором созданного словаря.
    """
    name = "Test vocabulary"
    data = VocabularyCreate(name=name)
    created_vocab = vocabulary_repo.create(data)

    found_vocab = vocabulary_repo.get_by_id(1)
    assert found_vocab is not None
    assert isinstance(found_vocab, Vocabulary)
    assert found_vocab.vocabulary_id == 1
    assert found_vocab.vocabulary_id == created_vocab.vocabulary_id


def test_get_vocabularies_names(vocabulary_repo):
    """
    Тест получения списка названий всех словарей.

    Предусловия:
        - В базе данных созданы два словаря с разными именами.

    Действие:
        - Вызывается метод get_vocabularies_names() репозитория.

    Ожидаемый результат:
        - Возвращается список строк с именами словарей.
        - Количество имён соответствует количеству созданных словарей.
        - Порядок элементов в списке соответствует порядку создания (или ожидаемому порядку).
    """
    data_s = [
        VocabularyCreate(name="Test vocabulary1"),
        VocabularyCreate(name="Test vocabulary2"),
    ]
    expected_vocab_names = [
        "Test vocabulary1",
        "Test vocabulary2",
    ]
    for data in data_s:
        vocabulary_repo.create(data)

    vocab_names = vocabulary_repo.get_vocabularies_names()

    assert len(expected_vocab_names) == len(vocab_names)
    assert expected_vocab_names[0] == vocab_names[0]
    assert expected_vocab_names[1] == vocab_names[1]


def test_delete_vocabulary_without_entries_and_dictations_is_successful(
    vocabulary_repo,
):
    """
    Тест успешного удаления словаря, у которого нет связанных записей и диктантов.

    Предусловия:
        - В базе данных создан словарь с именем "Test vocabulary".
        - Словарь не содержит записей (VocabularyEntry) и диктантов (Dictation).

    Действие:
        - Вызывается метод delete() репозитория с vocabulary_id созданного словаря.

    Ожидаемый результат:
        - Удаление проходит без исключений.
        - После удаления словарь не находится в базе данных (get_by_id возвращает None).
    """
    data = VocabularyCreate(name="Test vocabulary")
    created_vocab = vocabulary_repo.create(data)

    vocabulary_id = created_vocab.vocabulary_id
    vocabulary_repo.delete(vocabulary_id)

    vocabulary = vocabulary_repo.get_by_id(vocabulary_id)
    assert vocabulary is None


def test_delete_vocabulary_with_entries_and_dictations_is_successful(
    session, vocabulary_repo
):
    """
    Тест успешного каскадного удаления словаря вместе со всеми связанными записями и диктантами.

    Предусловия:
        - В базе данных созданы:
            - два слова (Banana, Apple),
            - два перевода (Банан, Яблоко),
            - один словарь (vocab1),
            - две записи словаря (VocabularyEntry), связывающие слова с переводами,
            - один диктант (Dictation), связанный с этим словарем.
        - Все объекты сохранены в базе данных.

    Действие:
        - Вызывается метод delete() репозитория с vocabulary_id = 1.

    Ожидаемый результат:
        - Удаление проходит без исключений.
        - После удаления словаря:
            - Количество записей (VocabularyEntry) с vocabulary_id = 1 равно 0.
            - Количество диктантов (Dictation) с vocabulary_id = 1 равно 0.
            - Общее количество словарей в базе данных равно 0.
        - (Подразумевается, что настроено каскадное удаление на уровне базы данных или в логике репозитория.)
    """
    words = [
        Word(text="Banana"),
        Word(text="Apple"),
    ]
    translations = [
        Translation(text="Банан"),
        Translation(text="Яблоко"),
    ]
    vocabularies = [
        Vocabulary(name="vocab1"),
    ]
    entries = [
        VocabularyEntry(
            vocabulary_id=1,
            word_id=1,
            translation_id=1,
        ),
        VocabularyEntry(
            vocabulary_id=1,
            word_id=2,
            translation_id=2,
        ),
    ]
    dictations = [Dictation(vocabulary_id=1, n_correct=1)]

    for word in words:
        session.add(word)
        session.commit()

    for translation in translations:
        session.add(translation)
        session.commit()

    for vocabulary in vocabularies:
        session.add(vocabulary)
        session.commit()

    for entry in entries:
        session.add(entry)
        session.commit()

    for dictation in dictations:
        session.add(dictation)
        session.commit()

    vocabulary_id = 1
    vocabulary_repo.delete(vocabulary_id)

    vocabulary_count = session.query(Vocabulary).count()
    entries_count = (
        session.query(VocabularyEntry)
        .where(VocabularyEntry.vocabulary_id == vocabulary_id)
        .count()
    )
    dictations_count = (
        session.query(Dictation).where(Dictation.vocabulary_id == vocabulary_id).count()
    )

    assert entries_count == 0
    assert dictations_count == 0
    assert vocabulary_count == 0


def test_delete_vocabulary_raises_value_error(vocabulary_repo):
    """
    Тест выбрасывания ValueError при попытке удалить несуществующий словарь.

    Предусловия:
        - В базе данных нет словаря с переданным идентификатором.

    Действие:
        - Вызывается метод delete() репозитория с несуществующим vocabulary_id.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что словарь с таким id не существует.
    """
    vocabulary_id = 1
    expected_error_msg = "Словаря с id=1 не существует"
    with pytest.raises(ValueError) as ve:
        vocabulary_repo.delete(vocabulary_id)

    assert ve.type == ValueError
    assert ve.value.args[0] == expected_error_msg


def test_list_of_vocabularies(vocabulary_repo):
    """
    Тест получения списка всех словарей с количеством слов в каждом.

    Предусловия:
        - В базе данных созданы два словаря с именами "Test vocabulary1" и "Test vocabulary2".
        - Словари не содержат записей (слов), поэтому words_count = 0.

    Действие:
        - Вызывается метод list() репозитория.

    Ожидаемый результат:
        - Возвращается список словарей, каждый из которых содержит поля:
            vocabulary_id, name, words_count.
        - Количество элементов в списке равно количеству созданных словарей.
        - Данные каждого словаря соответствуют ожидаемым (id, имя, количество слов).
    """
    data_s = [
        VocabularyCreate(name="Test vocabulary1"),
        VocabularyCreate(name="Test vocabulary2"),
    ]
    for data in data_s:
        vocabulary_repo.create(data)

    expected_vocabularies = [
        {
            "vocabulary_id": 1,
            "name": "Test vocabulary1",
            "words_count": 0,
        },
        {
            "vocabulary_id": 2,
            "name": "Test vocabulary2",
            "words_count": 0,
        },
    ]

    vocabularies = vocabulary_repo.list()
    assert len(expected_vocabularies) == len(vocabularies)
    for expected_vocabulary, vocabulary in zip(expected_vocabularies, vocabularies):
        for key, value in expected_vocabulary.items():
            assert vocabulary[key] == value


def test_get_vocabulary_with_entries(session, vocabulary_repo) -> dict | None:
    """
    Тест получения полной информации о словаре вместе со всеми его записями (слово + перевод).

    Предусловия:
        - Созданы два слова (Banana, Apple) и два перевода (Банан, Яблоко).
        - Создан словарь с именем "vocab1".
        - В словарь добавлены две записи (VocabularyEntry), связывающие слова с переводами.
        - Все объекты сохранены в базе данных.

    Действие:
        - Вызывается метод get_vocabulary_with_entries() с vocabulary_id = 1.

    Ожидаемый результат:
        - Возвращается словарь, содержащий:
            - vocabulary_id: 1,
            - name: "vocab1",
            - entries: список из двух словарей, каждый с полями word и translation.
        - Данные записей соответствуют созданным (Banana -> Банан, Apple -> Яблоко).
        - Порядок записей соответствует порядку добавления (Banana, Apple).
    """
    words = [
        Word(text="Banana"),
        Word(text="Apple"),
    ]
    translations = [
        Translation(text="Банан"),
        Translation(text="Яблоко"),
    ]
    vocabularies = [
        Vocabulary(name="vocab1"),
    ]
    entries = [
        VocabularyEntry(
            vocabulary_id=1,
            word_id=1,
            translation_id=1,
        ),
        VocabularyEntry(
            vocabulary_id=1,
            word_id=2,
            translation_id=2,
        ),
    ]

    for word in words:
        session.add(word)
        session.commit()

    for translation in translations:
        session.add(translation)
        session.commit()

    for vocabulary in vocabularies:
        session.add(vocabulary)
        session.commit()

    for entry in entries:
        session.add(entry)
        session.commit()

    expected_data = {
        "vocabulary_id": 1,
        "name": "vocab1",
        "entries": [
            {
                "word": "Banana",
                "translation": "Банан",
            },
            {
                "word": "Apple",
                "translation": "Яблоко",
            },
        ],
    }
    vocabulary_id = 1
    actual_data = vocabulary_repo.get_vocabulary_with_entries(vocabulary_id)

    assert expected_data["vocabulary_id"] == actual_data["vocabulary_id"]
    assert expected_data["name"] == actual_data["name"]
    assert expected_data["entries"] == actual_data["entries"]


def test_get_vocabulary_with_entries_returns_only_vocabulary_data(
    session, vocabulary_repo
) -> dict | None:
    """
    Тест получения данных словаря без записей (entries).

    Предусловия:
        - В базе данных создан словарь с именем "vocab1" и vocabulary_id = 1.
        - В словаре отсутствуют записи (связи слов и переводов).

    Действие:
        - Вызывается метод get_vocabulary_with_entries() с vocabulary_id = 1.

    Ожидаемый результат:
        - Возвращается словарь, содержащий только поля vocabulary_id и name.
        - Поле entries отсутствует или равно пустому списку (в зависимости от реализации).
        - Данные соответствуют созданному словарю.
    """
    vocabulary = Vocabulary(name="vocab1")
    session.add(vocabulary)
    session.commit()
    expected_data = {
        "vocabulary_id": 1,
        "name": "vocab1",
    }
    vocabulary_id = 1

    actual_data = vocabulary_repo.get_vocabulary_with_entries(vocabulary_id)

    assert expected_data["vocabulary_id"] == actual_data["vocabulary_id"]
    assert expected_data["name"] == actual_data["name"]


def test_get_vocabulary_with_entries_returns_none(
    session, vocabulary_repo
) -> dict | None:
    """
    Тест возврата None при запросе несуществующего словаря.

    Предусловия:
        - В базе данных нет словаря с vocabulary_id = 1.

    Действие:
        - Вызывается метод get_vocabulary_with_entries() с vocabulary_id = 1.

    Ожидаемый результат:
        - Метод возвращает None, так как словарь не найден.
    """
    vocabulary_id = 1
    actual_data = vocabulary_repo.get_vocabulary_with_entries(vocabulary_id)

    assert actual_data is None


def test_rename_vocabulary(session, vocabulary_repo):
    """
    Тест успешного переименования существующего словаря.

    Предусловия:
        - В базе данных создан словарь с именем "vocab1" и vocabulary_id = 1.

    Действие:
        - Вызывается метод rename() репозитория с vocabulary_id = 1 и новым именем "new_vocab1".

    Ожидаемый результат:
        - Метод возвращает обновлённый объект словаря.
        - Поле name обновлённого объекта равно "new_vocab1".
    """
    vocabulary = Vocabulary(name="vocab1")
    session.add(vocabulary)
    session.commit()

    vocabulary_id = 1
    name = "new_vocab1"
    vocabulary = vocabulary_repo.rename(vocabulary_id, name)

    assert vocabulary.name == name


def test_rename_vocabulary_raises_value_error(vocabulary_repo):
    """
    Тест выбрасывания ValueError при попытке переименовать несуществующий словарь.

    Предусловия:
        - В базе данных отсутствует словарь с vocabulary_id = 999.

    Действие:
        - Вызывается метод rename() репозитория с vocabulary_id = 999 и любым именем.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что словарь с указанным id не найден.
    """
    vocabulary_id = 999
    expected_error_msg = f"Словаря с id={vocabulary_id} не существует"
    with pytest.raises(ValueError, match=expected_error_msg):
        vocabulary_repo.rename(vocabulary_id, "new_name")


def test_get_by_id_returns_vocabulary(session, vocabulary_repo):
    """
    Тест проверяет получение словаря по его идентификатору через репозиторий словарей.

    Предусловия:
        - В базе данных создан словарь с именем "vocab1" и vocabulary_id = 1.

    Действие:
        - Вызывается метод get_by_id() репозитория словарей с id=1.

    Ожидаемый результат:
        - Возвращается объект словаря с полями:
            - vocabulary_id = 1,
            - name = "vocab1".
        - Объект не равен None.
    """
    vocabulary = Vocabulary(name="vocab1")
    session.add(vocabulary)
    session.commit()
    expected_data = {
        "vocabulary_id": 1,
        "name": "vocab1",
    }
    vocabulary_id = 1

    actual_vocabulary = vocabulary_repo.get_by_id(vocabulary_id)

    assert actual_vocabulary is not None
    assert actual_vocabulary.vocabulary_id == expected_data["vocabulary_id"]
    assert actual_vocabulary.name == expected_data["name"]


def test_get_by_id_returns_none(vocabulary_repo):
    """
    Тест проверяет, что метод get_by_id() возвращает None
    при запросе несуществующего словаря.

    Предусловия:
        - В базе данных нет словаря с id=1.

    Действие:
        - Вызывается метод get_by_id() репозитория словарей с id=1.

    Ожидаемый результат:
        - Метод возвращает None.
    """
    actual_vocabulary = vocabulary_repo.get_by_id(1)

    assert actual_vocabulary is None
