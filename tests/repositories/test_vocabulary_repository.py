import re
import pytest

from tests.conftest import test_vocabulary_with_entries, test_vocabulary_without_entries
from tests.factories.factories import (
    create_vocabulary,
    create_entry,
    create_word,
    create_translation,
)

from repositories.entries import VocabularyEntriesRepository

from schemas.vocabulary import VocabularyCreate

from models.word import Word
from models.translation import Translation
from models.dictation import Dictation
from models.entries import VocabularyEntry
from models.vocabulary import Vocabulary
from core.exceptions import NotFoundError, ValidationError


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
    expected_error_msg = f"Словарь с таким названием(<{data.name}>) уже существует"

    with pytest.raises(ValidationError, match=re.escape(expected_error_msg)):
        vocabulary_repo.create(data)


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
    session, vocabulary_repo, test_vocabulary_with_entries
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
    vocabulary_id = test_vocabulary_with_entries.vocabulary_id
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
    with pytest.raises(NotFoundError, match=expected_error_msg):
        vocabulary_repo.delete(vocabulary_id)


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


def test_get_vocabulary(vocabulary_repo, test_vocabulary_with_entries) -> dict | None:
    """
    Тест получения полной информации о словаре вместе со всеми его записями (слово + перевод).

    Предусловия:
        - Созданы два слова (Banana, Apple) и два перевода (Банан, Яблоко).
        - Создан словарь с именем "vocab1".
        - В словарь добавлены две записи (VocabularyEntry), связывающие слова с переводами.
        - Все объекты сохранены в базе данных.

    Действие:
        - Вызывается метод get() с vocabulary_id = 1.

    Ожидаемый результат:
        - Возвращается словарь, содержащий:
            - vocabulary_id: 1,
            - name: "vocab1",
            - entries: список из двух словарей, каждый с полями word и translation.
        - Данные записей соответствуют созданным (Banana -> Банан, Apple -> Яблоко).
        - Порядок записей соответствует порядку добавления (Banana, Apple).
    """
    expected_data = {
        "vocabulary_id": 1,
        "name": "vocab",
        "entries": [
            {
                "entry_id": 1,
                "word": "blabla",
                "translation": "блабла",
            },
            {
                "entry_id": 2,
                "word": "bla",
                "translation": "бла",
            },
        ],
        "dictations": [
            {
                "dictation_id": 1,
                "n_correct": 1,
            },
            {
                "dictation_id": 2,
                "n_correct": 2,
            },
        ],
    }
    vocabulary_id = test_vocabulary_with_entries.vocabulary_id
    actual_data = vocabulary_repo.get(vocabulary_id)

    assert expected_data["vocabulary_id"] == actual_data["vocabulary_id"]
    assert expected_data["name"] == actual_data["name"]
    assert expected_data["entries"] == actual_data["entries"]
    for expected_dictation, actual_dictation in zip(
        expected_data["dictations"], actual_data["dictations"]
    ):
        for key, value in expected_dictation.items():
            assert actual_dictation[key] == value


def test_get_vocabulary_returns_only_vocabulary_data(
    vocabulary_repo, test_vocabulary_without_entries
) -> dict | None:
    """
    Тест получения данных словаря без записей (entries).

    Предусловия:
        - В базе данных создан словарь с именем "vocab1" и vocabulary_id = 1.
        - В словаре отсутствуют записи (связи слов и переводов).

    Действие:
        - Вызывается метод get() с vocabulary_id = 1.

    Ожидаемый результат:
        - Возвращается словарь, содержащий только поля vocabulary_id и name.
        - Поле entries отсутствует или равно пустому списку (в зависимости от реализации).
        - Данные соответствуют созданному словарю.
    """
    expected_data = {
        "vocabulary_id": 1,
        "name": "vocabulary",
    }
    vocabulary_id = test_vocabulary_without_entries.vocabulary_id

    actual_data = vocabulary_repo.get(vocabulary_id)

    assert expected_data["vocabulary_id"] == actual_data["vocabulary_id"]
    assert expected_data["name"] == actual_data["name"]


def test_rename_vocabulary(session, vocabulary_repo, test_vocabulary_without_entries):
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
    vocabulary_id = test_vocabulary_without_entries.vocabulary_id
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
    with pytest.raises(NotFoundError, match=expected_error_msg):
        vocabulary_repo.rename(vocabulary_id, "new_name")


def test_get_by_id_returns_vocabulary(vocabulary_repo, test_vocabulary_without_entries):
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
    expected_data = {
        "vocabulary_id": 1,
        "name": "vocabulary",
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


def test_import_data_successful_creates_new_entries(session, vocabulary_repo):
    """
    Тест успешного импорта новых пар слов и переводов в словарь.

    Предусловия:
        - Создан словарь с vocabulary_id=1.

    Действие:
        - Вызывается import_data() с массивом из двух пар (word, translation).

    Ожидаемый результат:
        - imported = 2 (обе пары добавлены).
        - skipped = 0.
        - errors = [].
        - В словаре появилось две записи.
    """
    vocab = create_vocabulary(session)
    data = [
        {"word": "apple", "translation": "яблоко"},
        {"word": "bread", "translation": "хлеб"},
    ]
    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 2
    assert report["skipped"] == 0
    assert report["errors"] == []

    entries_repo = VocabularyEntriesRepository(session)
    entries_count = entries_repo.get_entries_count(vocab.vocabulary_id)
    assert entries_count == 2


def test_import_data_skips_existing_entries(session, vocabulary_repo):
    """
    Тест, что существующие в словаре пары пропускаются при импорте.

    Предусловия:
        - Создан словарь и в нём уже есть запись (apple -> яблоко).

    Действие:
        - Импортируем ту же пару + новую пару (bread -> хлеб).

    Ожидаемый результат:
        - imported = 1 (только новая пара добавлена).
        - skipped = 1 (существующая пара пропущена).
        - errors = [].
    """
    vocab = create_vocabulary(session)
    word = create_word(session, text="apple")
    translation = create_translation(session, text="яблоко")
    create_entry(session, vocabulary=vocab, word=word, translation=translation)

    data = [
        {"word": "apple", "translation": "яблоко"},
        {"word": "bread", "translation": "хлеб"},
    ]
    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 1
    assert report["skipped"] == 1
    assert report["errors"] == []


def test_import_data_handles_missing_word_or_translation(session, vocabulary_repo):
    """
    Тест обработки некорректных данных: отсутствует слово или перевод.

    Предусловия:
        - Создан словарь.

    Действие:
        - Импортируем массив, где у одного объекта нет ключа "word",
          у другого нет "translation", третий полностью корректный.

    Ожидаемый результат:
        - imported = 1 (только корректная пара добавлена).
        - skipped = 0.
        - errors содержит два сообщения об ошибках.
    """
    vocab = create_vocabulary(session)
    data = [
        {"translation": "яблоко"},
        {"word": "apple"},
        {"word": "bread", "translation": "хлеб"},
    ]
    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 1
    assert report["skipped"] == 0
    assert len(report["errors"]) == 2
    assert "Строка 1: отсутствует слово или перевод" in report["errors"][0]
    assert "Строка 2: отсутствует слово или перевод" in report["errors"][1]


def test_import_data_handles_error_creating_word(session, vocabulary_repo):
    """
    Тест обработки ошибки при создании нового слова (например, слишком длинное слово).

    Предусловия:
        - Создан словарь.
        - В БД есть ограничение длины для поля text (например, 20 символов).

    Действие:
        - Импортируем слово длиной 100 символов.

    Ожидаемый результат:
        - imported = 0.
        - skipped = 0.
        - errors содержит сообщение об ошибке создания слова.
    """
    vocab = create_vocabulary(session)
    long_word = "a" * 101
    data = [{"word": long_word, "translation": "перевод"}]

    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 0
    assert report["skipped"] == 0
    assert len(report["errors"]) == 1
    assert "ошибка создания слова" in report["errors"][0].lower()


def test_import_data_handles_error_creating_translation(session, vocabulary_repo):
    """
    Тест обработки ошибки при создании нового перевода (например, слишком длинный перевод).

    Предусловия:
        - Создан словарь.
        - В БД есть ограничение длины для поля text.

    Действие:
        - Импортируем перевод длиной 100 символов.

    Ожидаемый результат:
        - imported = 0.
        - skipped = 0.
        - errors содержит сообщение об ошибке создания перевода.
    """
    vocab = create_vocabulary(session)
    long_translation = "a" * 101
    data = [{"word": "слово", "translation": long_translation}]

    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 0
    assert report["skipped"] == 0
    assert len(report["errors"]) == 1
    assert "ошибка создания перевода" in report["errors"][0].lower()


def test_import_data_handles_error_creating_entry_due_to_invalid_vocabulary(
    session, vocabulary_repo
):
    """
    Тест обработки ошибки при создании записи из-за несуществующего словаря.

    Предусловия:
        - Словаря с переданным vocabulary_id не существует.

    Действие:
        - Вызывается import_data() с несуществующим vocabulary_id.

    Ожидаемый результат:
        - imported = 0.
        - skipped = 0.
        - errors содержит сообщение об ошибке создания записи (нарушение внешнего ключа).
    """
    invalid_vocabulary_id = 9999
    data = [{"word": "apple", "translation": "яблоко"}]
    expected_error_msg = f"Словаря с id={invalid_vocabulary_id} не существует"

    with pytest.raises(NotFoundError, match=expected_error_msg):
        vocabulary_repo.import_data(invalid_vocabulary_id, data)


def test_import_data_with_empty_list(session, vocabulary_repo):
    """
    Тест импорта пустого списка данных.

    Предусловия:
        - Создан словарь.

    Действие:
        - Вызывается import_data() с пустым массивом.

    Ожидаемый результат:
        - imported = 0.
        - skipped = 0.
        - errors = [].
    """
    vocab = create_vocabulary(session)
    report = vocabulary_repo.import_data(vocab.vocabulary_id, [])

    assert report["imported"] == 0
    assert report["skipped"] == 0
    assert report["errors"] == []


def test_import_data_with_duplicate_pairs_in_same_file(session, vocabulary_repo):
    """
    Тест обработки дублирующихся пар внутри одного импортируемого файла.

    Предусловия:
        - Создан словарь.

    Действие:
        - Импортируем массив, где одна и та же пара встречается дважды.

    Ожидаемый результат:
        - imported = 1 (только первое вхождение создаёт запись).
        - skipped = 1 (второе вхождение пропускается).
        - errors = [].
    """
    vocab = create_vocabulary(session)
    data = [
        {"word": "apple", "translation": "яблоко"},
        {"word": "apple", "translation": "яблоко"},
    ]
    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 1
    assert report["skipped"] == 1
    assert report["errors"] == []


def test_import_data_reuses_existing_words_and_translations(
    session, vocabulary_repo, test_vocabulary_with_entries
):
    """
    Тест, что существующие в глобальной таблице слова и переводы переиспользуются,
    а не создаются заново при импорте.

    Предусловия:
        - Созданы слово "apple" и перевод "яблоко" (глобально, без привязки к словарю).

    Действие:
        - Импортируем пару "apple" -> "яблоко" в новый словарь.

    Ожидаемый результат:
        - imported = 1 (запись создана).
        - skipped = 0.
        - В БД не появляются дубликаты слова и перевода (количество записей в word и translation не увеличивается).
    """
    vocab = create_vocabulary(session)

    initial_word_count = session.query(Word).count()
    initial_translation_count = session.query(Translation).count()

    data = [{"word": "bla", "translation": "бла"}]
    report = vocabulary_repo.import_data(vocab.vocabulary_id, data)

    assert report["imported"] == 1
    assert report["skipped"] == 0
    assert report["errors"] == []
    assert session.query(Word).count() == initial_word_count
    assert session.query(Translation).count() == initial_translation_count


def test_load_successful(session, vocabulary_repo):
    """
    Тест успешного создания словаря и импорта данных через метод load().

    Предусловия:
        - Словаря с именем "New vocab" в базе нет.

    Действие:
        - Вызывается load() с валидными данными словаря и списком пар (word, translation).

    Ожидаемый результат:
        - Возвращается словарь с ключами vocabulary и report.
        - Словарь содержит корректные поля (vocabulary_id, name).
        - report содержит imported=1, skipped=0, errors=[].
        - В словаре создана одна запись.
    """
    voc_data = VocabularyCreate(name="New vocab")
    data = [{"word": "apple", "translation": "яблоко"}]

    result = vocabulary_repo.load(voc_data, data)

    assert "vocabulary" in result
    assert "report" in result

    vocabulary = result["vocabulary"]
    assert vocabulary.vocabulary_id is not None
    assert vocabulary.name == "New vocab"

    report = result["report"]
    assert report["imported"] == 1
    assert report["skipped"] == 0
    assert report["errors"] == []

    # Проверяем, что запись действительно создана
    from repositories.entries import VocabularyEntriesRepository

    entries_repo = VocabularyEntriesRepository(session)
    entries_count = entries_repo.get_entries_count(vocabulary.vocabulary_id)
    assert entries_count == 1


def test_load_raises_error_on_duplicate_name(session, vocabulary_repo):
    """
    Тест проверяет, что при попытке создать словарь с уже существующим именем
    метод load() выбрасывает исключение (ValueError или кастомное).

    Предусловия:
        - В базе уже есть словарь с именем "Existing vocab".

    Действие:
        - Вызывается load() с тем же именем.

    Ожидаемый результат:
        - Выбрасывается исключение (ValueError) с сообщением о дублировании.
    """
    create_vocabulary(session, name="Existing vocab")

    voc_data = VocabularyCreate(name="Existing vocab")
    data = [{"word": "apple", "translation": "яблоко"}]
    expected_error_msg = (
        f"Словарь с таким названием(<{voc_data.name}>) уже существует"
    )

    with pytest.raises(ValidationError, match=re.escape(expected_error_msg)) as exc_info:
        vocabulary_repo.load(voc_data, data)


def test_load_handles_import_errors_gracefully(session, vocabulary_repo):
    """
    Тест проверяет, что при ошибках в импортируемых данных (отсутствие слова или перевода)
    словарь всё равно создаётся, а ошибки возвращаются в отчёте.

    Предусловия:
        - Словаря с именем "Vocab with errors" нет.

    Действие:
        - Вызывается load() с данными, содержащими некорректную пару (без слова).

    Ожидаемый результат:
        - Словарь создаётся успешно.
        - Отчёт содержит imported=0, skipped=0, errors с сообщением об ошибке.
    """
    voc_data = VocabularyCreate(name="Vocab with errors")
    data = [
        {"translation": "яблоко"},  # нет слова
        {"word": "apple", "translation": "яблоко"},  # корректная
    ]

    result = vocabulary_repo.load(voc_data, data)

    vocabulary = result["vocabulary"]
    assert vocabulary.name == "Vocab with errors"

    report = result["report"]
    assert report["imported"] == 1
    assert report["skipped"] == 0
    assert len(report["errors"]) == 1
    assert "Строка 1: отсутствует слово или перевод" in report["errors"][0]


def test_load_with_empty_data(session, vocabulary_repo):
    """
    Тест проверяет, что при передаче пустого списка данных словарь создаётся,
    а отчёт показывает 0 импортированных записей.

    Предусловия:
        - Словаря с именем "Empty vocab" нет.

    Действие:
        - Вызывается load() с пустым списком.

    Ожидаемый результат:
        - Словарь создан.
        - report содержит imported=0, skipped=0, errors=[].
    """
    voc_data = VocabularyCreate(name="Empty vocab")
    data = []

    result = vocabulary_repo.load(voc_data, data)

    vocabulary = result["vocabulary"]
    assert vocabulary.name == "Empty vocab"

    report = result["report"]
    assert report["imported"] == 0
    assert report["skipped"] == 0
    assert report["errors"] == []

    from repositories.entries import VocabularyEntriesRepository

    entries_repo = VocabularyEntriesRepository(session)
    entries_count = entries_repo.get_entries_count(vocabulary.vocabulary_id)
    assert entries_count == 0
