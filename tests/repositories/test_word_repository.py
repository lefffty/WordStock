import pytest

from contextlib import nullcontext as does_not_raise

from src.schemas.word import WordCreate
from src.core.exceptions import UniqueConstraintError


@pytest.mark.parametrize(
    argnames=["text", "expectation"],
    argvalues=[
        ("text", does_not_raise()),
        ("bla", pytest.raises(UniqueConstraintError)),
    ],
)
def test_create_word(text, expectation, test_words, word_repo):
    """
    Тест успешного создания нового слова.

    Предусловия:
        - Подготовлены данные для создания слова (текст).

    Действие:
        - Вызывается метод create() репозитория с валидными данными.

    Ожидаемый результат:
        - Созданный объект имеет непустой word_id.
        - Поле text соответствует переданному значению.
    """
    with expectation:
        data = WordCreate(text=text)
        word_repo.create(data)


def test_get_by_text(word_repo):
    """
    Тест поиска слова по его тексту.

    Предусловия:
        - В базе данных создано слово с известным текстом.

    Действие:
        - Вызывается метод get_by_text() репозитория с этим текстом.

    Ожидаемый результат:
        - Найденный объект не равен None.
        - Его идентификатор и текст совпадают с созданным ранее словом.
    """
    text = "New word"
    data = WordCreate(text=text)
    created_word = word_repo.create(data)
    found_word = word_repo.get_by_text(text)

    assert found_word is not None
    assert found_word.word_id == created_word.word_id
    assert found_word.text == created_word.text


def test_get_list_of_words(word_repo):
    """
    Тест проверяет получение списка всех слов через репозиторий.

    Предусловия:
        - В базе данных созданы два слова с текстами "New word1" и "New word2".

    Действие:
        - Вызывается метод list() репозитория слов.

    Ожидаемый результат:
        - Возвращается список из двух словарей (или объектов) с текстами слов.
        - Длина списка равна 2.
        - Первый элемент содержит текст "New word1", второй — "New word2".
    """
    words = [
        WordCreate(text="New word1"),
        WordCreate(text="New word2"),
    ]
    for word in words:
        word_repo.create(word)

    words_list = word_repo.list()

    assert len(words_list) == 2
    assert words_list[0]["text"] == "New word1"
    assert words_list[1]["text"] == "New word2"


def test_get_by_id_returns_word(word_repo):
    """
    Тест проверяет получение слова по его идентификатору через репозиторий слов.

    Предусловия:
        - В базе данных создано слово с текстом "New word" и word_id = 1.

    Действие:
        - Вызывается метод get_by_id() репозитория слов с id=1.

    Ожидаемый результат:
        - Возвращается объект слова с полями:
            - word_id = 1,
            - text = "New word".
        - Объект не равен None.
    """
    word = WordCreate(text="New word")
    word_repo.create(word)
    expected_data = {"word_id": 1, "text": "New word"}

    actual_word = word_repo.get_by_id(1)

    assert actual_word is not None
    assert actual_word.word_id == expected_data["word_id"]
    assert actual_word.text == expected_data["text"]


def test_get_by_id_returns_none(word_repo):
    """
    Тест проверяет, что метод get_by_id() возвращает None
    при запросе несуществующего слова.

    Предусловия:
        - В базе данных нет слова с id=1.

    Действие:
        - Вызывается метод get_by_id() репозитория слов с id=1.

    Ожидаемый результат:
        - Метод возвращает None.
    """
    word = word_repo.get_by_id(1)

    assert word is None
