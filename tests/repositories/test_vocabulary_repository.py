import re
import pytest

from contextlib import nullcontext as does_not_raise

from tests.factories.factories import (
    create_vocabulary,
)

from src.schemas.vocabulary import VocabularyCreate

from src.models.word import Word
from src.models.translation import Translation
from src.models.dictation import Dictation
from src.models.entries import VocabularyEntry
from src.models.vocabulary import Vocabulary

from src.core.exceptions import NotFoundError, ValidationError
from src.core.constants import WordConsts, TranslationConsts
from src.core.errors import VocabularyErrors


@pytest.mark.parametrize(
    argnames=["name", "expectation"],
    argvalues=[
        ("vocabulary", does_not_raise()),
        (
            "vocab",
            pytest.raises(
                ValidationError,
                match=re.escape(VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format("vocab")),
            ),
        ),
    ],
)
def test_create_vocabulary_with_new_name(
    name, expectation, vocabulary_repo, test_vocabulary_with_entries
):
    """
    Проверяет создание словаря через репозиторий VocabularyRepository с разными именами.

    Параметризованный тест:
        - name = "vocabulary" – новое имя, отсутствующее в базе.
          Ожидается успешное создание без исключений.
        - name = "vocab" – имя, которое уже существует (создаётся в фикстуре test_vocabulary_with_entries).
          Ожидается выбрасывание ValidationError с сообщением о дублировании.

    Предусловия:
        - В базе данных уже есть словарь с именем "vocab" (фикстура test_vocabulary_with_entries).
        - Репозиторий vocabulary_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект VocabularyCreate с переданным именем.
        - Вызывается vocabulary_repo.create(data).

    Ожидаемый результат:
        - Для нового имени словарь создаётся успешно (исключение не выбрасывается).
        - Для существующего имени выбрасывается ValidationError с соответствующим сообщением.
    """
    data = VocabularyCreate(name=name)
    with expectation:
        vocabulary_repo.create(data)


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "exist"],
    argvalues=[
        (1, True),
        (999, False),
    ],
)
def test_get_by_id(
    vocabulary_id, exist, vocabulary_repo, test_vocabulary_without_entries
):
    """
    Проверяет получение словаря по идентификатору через репозиторий VocabularyRepository.

    Параметризованный тест:
        - vocabulary_id = 1 – существующий словарь (создаётся в фикстуре test_vocabulary_without_entries).
          Ожидается, что метод вернёт объект Vocabulary (не None).
        - vocabulary_id = 999 – несуществующий идентификатор.
          Ожидается, что метод вернёт None.

    Предусловия:
        - В базе данных существует словарь с vocabulary_id = 1 (фикстура test_vocabulary_without_entries).
        - Репозиторий vocabulary_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается vocabulary_repo.get_by_id(vocabulary_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для vocabulary_id = 1 возвращается объект Vocabulary (не None).
        - Для vocabulary_id = 999 возвращается None.
    """
    vocabulary = vocabulary_repo.get_by_id(vocabulary_id)

    if exist:
        assert vocabulary is not None
    else:
        assert vocabulary is None


def test_get_vocabularies_names(vocabulary_repo, test_vocabulary_with_entries):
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
    expected_no_vocab_names = 1
    vocab_names = vocabulary_repo.get_vocabularies_names()

    assert expected_no_vocab_names == len(vocab_names)
    assert vocab_names[0] == "vocab"


def test_delete_vocabulary_without_entries_and_dictations_is_successful(
    vocabulary_repo, test_vocabulary_without_entries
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
    vocabulary_id = test_vocabulary_without_entries.vocabulary_id

    with does_not_raise():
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
    with pytest.raises(
        NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(vocabulary_id)
    ):
        vocabulary_repo.delete(vocabulary_id)


@pytest.mark.parametrize(
    argnames=["search_value", "expected_vocabularies"],
    argvalues=[
        (
            None,
            [
                {
                    "vocabulary_id": 1,
                    "name": "vocab",
                    "words_count": 2,
                },
                {
                    "vocabulary_id": 2,
                    "name": "vocabulary",
                    "words_count": 0,
                },
            ],
        ),
        (
            "vocabular",
            [                
                {
                    "vocabulary_id": 2,
                    "name": "vocabulary",
                    "words_count": 0,
                },
            ]
        ),
        (
            "common",
            []
        ),
    ]
)
def test_list_of_vocabularies(
    search_value,
    expected_vocabularies,
    vocabulary_repo,
    test_vocabulary_with_entries,
    test_vocabulary_without_entries,
):
    """
    Тест получения списка всех словарей с количеством слов в каждом.

    Предусловия:
        - В базе данных созданы два словаря с именами "vocab" и "vocabulary".
        - Словари не содержат записей (слов), поэтому words_count = 0.

    Действие:
        - Вызывается метод list() репозитория.

    Ожидаемый результат:
        - Возвращается список словарей, каждый из которых содержит поля:
            vocabulary_id, name, words_count.
        - Количество элементов в списке равно количеству созданных словарей.
        - Данные каждого словаря соответствуют ожидаемым (id, имя, количество слов).
    """
    vocabularies = vocabulary_repo.list(search_value)
    assert len(expected_vocabularies) == len(vocabularies)
    for expected_vocabulary, vocabulary in zip(expected_vocabularies, vocabularies):
        for key, value in expected_vocabulary.items():
            assert vocabulary[key] == value


def test_get_vocabulary_with_entries_data(
    vocabulary_repo, test_vocabulary_with_entries
) -> dict | None:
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
                "direction": "слово -> перевод",
            },
            {
                "dictation_id": 2,
                "n_correct": 2,
                "direction": "слово -> перевод",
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


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "name", "expectation"],
    argvalues=[
        (1, "new_vocab1", does_not_raise()),
        (
            999,
            "new_vocab1",
            pytest.raises(NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)),
        ),
    ],
)
def test_rename_vocabulary(
    vocabulary_id, name, expectation, vocabulary_repo, test_vocabulary_without_entries
):
    """
    Проверяет переименование словаря через репозиторий VocabularyRepository.

    Параметризованный тест:
        - vocabulary_id = 1, name = "new_vocab1" – существующий словарь переименовывается.
          Ожидается успешное переименование без исключений.
        - vocabulary_id = 999, name = "new_vocab1" – несуществующий словарь.
          Ожидается выбрасывание NotFoundError с сообщением о том, что словарь не найден.

    Предусловия:
        - В базе данных существует словарь с vocabulary_id = 1 (фикстура test_vocabulary_without_entries).
        - Словаря с vocabulary_id = 999 не существует.
        - Репозиторий vocabulary_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается vocabulary_repo.rename(vocabulary_id, name) с переданными параметрами.

    Ожидаемый результат:
        - Для существующего словаря переименование проходит успешно (исключение не выбрасывается).
        - Для несуществующего словаря выбрасывается NotFoundError с соответствующим сообщением.
    """
    with expectation:
        vocabulary_repo.rename(vocabulary_id, name)


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "exists"],
    argvalues=[
        (1, True),
        (999, False),
    ],
)
def test_get_by_id(
    vocabulary_id, exists, vocabulary_repo, test_vocabulary_without_entries
):
    """
    Проверяет получение словаря по идентификатору через репозиторий VocabularyRepository.

    Параметризованный тест:
        - vocabulary_id = 1 – существующий словарь (создаётся в фикстуре test_vocabulary_without_entries).
          Ожидается, что метод вернёт объект Vocabulary (не None).
        - vocabulary_id = 999 – несуществующий идентификатор.
          Ожидается, что метод вернёт None.

    Предусловия:
        - В базе данных существует словарь с vocabulary_id = 1 (фикстура test_vocabulary_without_entries).
        - Репозиторий vocabulary_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается vocabulary_repo.get_by_id(vocabulary_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для vocabulary_id = 1 возвращается объект Vocabulary (не None).
        - Для vocabulary_id = 999 возвращается None.
    """
    actual_vocabulary = vocabulary_repo.get_by_id(vocabulary_id)

    if exists:
        assert actual_vocabulary is not None
    else:
        assert actual_vocabulary is None


@pytest.mark.parametrize(
    argnames=["data", "expectation", "vocabulary_id", "imported", "skipped", "errors"],
    argvalues=[
        (
            [
                {"word": "apple", "translation": "яблоко"},
                {"word": "apple", "translation": "яблоко"},
            ],
            does_not_raise(),
            1,
            1,
            1,
            [],
        ),
        (
            [
                {"word": "apple", "translation": "яблоко"},
                {"word": "bread", "translation": "хлеб"},
            ],
            does_not_raise(),
            1,
            2,
            0,
            [],
        ),
        (
            [
                {"word": "bla", "translation": "бла"},
                {"word": "bread", "translation": "хлеб"},
            ],
            does_not_raise(),
            1,
            1,
            1,
            [],
        ),
        (
            [
                {"translation": "яблоко"},
                {"word": "apple"},
                {"word": "bread", "translation": "хлеб"},
            ],
            does_not_raise(),
            1,
            1,
            0,
            [
                "Строка 1: отсутствует слово или перевод",
                "Строка 2: отсутствует слово или перевод",
            ],
        ),
        (
            [{"word": "a" * (WordConsts.TEXT_MAX_LENGTH + 1), "translation": "перевод"}],
            does_not_raise(),
            1,
            0,
            0,
            [f"Строка 1: ошибка создания слова '{"a" * (WordConsts.TEXT_MAX_LENGTH + 1)}':"],
        ),
        (
            [{"word": "word", "translation": "a" * (TranslationConsts.TEXT_MAX_LENGTH + 1)}],
            does_not_raise(),
            1,
            0,
            0,
            [
                f"Строка 1: ошибка создания перевода '{"a" * (TranslationConsts.TEXT_MAX_LENGTH + 1)}':"
            ],
        ),
        (
            [],
            pytest.raises(NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(9999)),
            9999,
            0,
            0,
            [],
        ),
        (
            [],
            does_not_raise(),
            1,
            0,
            0,
            [],
        ),
    ],
)
def test_import_data(
    data,
    expectation,
    vocabulary_id,
    imported,
    skipped,
    errors,
    vocabulary_repo,
    test_vocabulary_with_entries,
):
    """
    Проверяет импорт данных (список пар слово-перевод) в словарь через репозиторий VocabularyRepository.

    Параметризованный тест охватывает различные сценарии импорта:
        - Дублирующиеся пары внутри одного файла.
        - Импорт двух разных корректных пар.
        - Импорт с дубликатами, часть которых уже существует в словаре.
        - Некорректные данные: отсутствие поля "word" или "translation".
        - Ошибка создания слова (превышение максимальной длины).
        - Ошибка создания перевода (превышение максимальной длины).
        - Импорт в несуществующий словарь (должна быть ошибка 404).
        - Импорт пустого списка в существующий словарь.

    Предусловия:
        - В базе данных существует словарь с vocabulary_id = 1 (фикстура test_vocabulary_with_entries).
        - Репозиторий vocabulary_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается vocabulary_repo.import_data(vocabulary_id, data) с переданными данными.

    Ожидаемый результат:
        - Для каждого сценария проверяется, что исключение (если ожидается) выбрасывается.
        - Количество импортированных (imported), пропущенных (skipped) и ошибок (errors) соответствует ожидаемым значениям.
    """
    with expectation:
        report = vocabulary_repo.import_data(vocabulary_id, data)

        assert imported == report["imported"]
        assert skipped == report["skipped"]
        assert len(errors) == len(report["errors"])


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


@pytest.mark.parametrize(
    argnames=["name", "data", "expectation", "imported", "skipped", "errors"],
    argvalues=[
        (
            "New vocab",
            [{"word": "apple", "translation": "яблоко"}],
            does_not_raise(),
            1,
            0,
            [],
        ),
        (
            "vocab",
            [{"word": "apple", "translation": "яблоко"}],
            pytest.raises(
                ValidationError,
                match=re.escape(VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format("vocab")),
            ),
            0,
            0,
            [],
        ),
        (
            "Vocab with errors",
            [
                {"translation": "яблоко"},
                {"word": "apple", "translation": "яблоко"},
            ],
            does_not_raise(),
            1,
            0,
            [""],
        ),
        (
            "Empty vocab",
            [],
            does_not_raise(),
            0,
            0,
            [],
        ),
    ],
)
def test_load(
    name,
    data,
    expectation,
    imported,
    skipped,
    errors,
    vocabulary_repo,
    test_vocabulary_with_entries,
):
    """
    Проверяет метод load репозитория VocabularyRepository, который создаёт новый словарь
    и одновременно импортирует в него переданные пары слово-перевод.

    Параметризованный тест:
        - name = "New vocab", data = [{"word": "apple", "translation": "яблоко"}] – успешное создание словаря и импорт.
        - name = "vocab" – имя уже существует, ожидается ValidationError.
        - name = "Vocab with errors", data содержит некорректную запись – ожидается частичный импорт (одна запись добавлена, одна ошибка).
        - name = "Empty vocab", data = [] – пустой импорт.

    Предусловия:
        - В базе данных уже есть словарь с именем "vocab" (фикстура test_vocabulary_with_entries).
        - Репозиторий vocabulary_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект VocabularyCreate с переданным именем.
        - Вызывается vocabulary_repo.load(voc_data, data).

    Ожидаемый результат:
        - Для каждого сценария проверяется, что исключение (если ожидается) выбрасывается.
        - Созданный словарь имеет правильное имя.
        - Отчёт (report) содержит ожидаемые значения imported, skipped и количество ошибок.
    """
    with expectation:
        voc_data = VocabularyCreate(name=name)

        result = vocabulary_repo.load(voc_data, data)
        vocabulary = result["vocabulary"]
        report = result["report"]

        assert vocabulary["name"] == name
        assert report["imported"] == imported
        assert report["skipped"] == skipped
        assert len(report["errors"]) == len(errors)


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "expectation", "expected_name", "expected_entries"],
    argvalues=[
        (
            999,
            pytest.raises(NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)),
            None,
            None,
        ),
        (
            1,
            does_not_raise(),
            "vocab",
            [
                {"word": "blabla", "translation": "блабла"},
                {"word": "bla", "translation": "бла"},
            ],
        ),
        (2, does_not_raise(), "vocabulary", []),
    ],
)
def test_get_export_version(
    vocabulary_id,
    expectation,
    expected_name,
    expected_entries,
    vocabulary_repo,
    test_vocabulary_with_entries,
    test_vocabulary_without_entries,
):
    with expectation:
        name, entries = vocabulary_repo.get_export_version(vocabulary_id)

        assert name == expected_name
        assert entries == expected_entries
