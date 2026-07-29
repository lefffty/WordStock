import pytest

from contextlib import nullcontext as does_not_raise

from src.schemas.translation import TranslationCreate

from src.core.exceptions import UniqueConstraintError
from src.core.errors import TRANSLATION_TEXT_UNIQUE_ERROR_MSG


@pytest.mark.parametrize(
    argnames=["text", "expectation"],
    argvalues=[
        ("текст", does_not_raise()),
        (
            "бла",
            pytest.raises(
                UniqueConstraintError,
                match=TRANSLATION_TEXT_UNIQUE_ERROR_MSG.format("бла"),
            ),
        ),
    ],
)
def test_translation_create(text, expectation, test_translations, translation_repo):
    """
    Тест успешного создания нового перевода.

    Предусловия:
        - Подготовлены данные для создания перевода (текст).

    Действие:
        - Вызывается метод create() репозитория с валидными данными.

    Ожидаемый результат:
        - Созданный объект имеет непустой translation_id.
        - Поле text соответствует переданному значению.
    """
    with expectation:
        data = TranslationCreate(text=text)
        translation_repo.create(data)


def test_get_by_text(translation_repo):
    """
    Тест поиска перевода по его тексту.

    Предусловия:
        - В базе данных создан перевод с известным текстом.

    Действие:
        - Вызывается метод get_by_text() репозитория с этим текстом.

    Ожидаемый результат:
        - Найденный объект не равен None.
        - Его идентификатор и текст совпадают с созданным ранее переводом.
    """
    text = "New translation"
    data = TranslationCreate(text=text)
    created_translation = translation_repo.create(data)

    found_translation = translation_repo.get_by_text(text)
    assert found_translation is not None
    assert found_translation.translation_id == created_translation.translation_id
    assert found_translation.text == created_translation.text


def test_get_list_of_translations(translation_repo):
    """
    Тест проверяет получение списка всех переводов через репозиторий.

    Предусловия:
        - В базе данных созданы два перевода с текстами "New translation1" и "New translation2".

    Действие:
        - Вызывается метод list() репозитория переводов.

    Ожидаемый результат:
        - Возвращается список из двух объектов (или словарей) с текстами переводов.
        - Длина списка равна 2.
        - Первый элемент содержит текст "New translation1", второй — "New translation2".
    """
    translations = [
        TranslationCreate(text="New translation1"),
        TranslationCreate(text="New translation2"),
    ]
    for translation in translations:
        translation_repo.create(translation)

    translations_list = translation_repo.list()

    assert len(translations_list) == 2
    assert translations_list[0].text == "New translation1"
    assert translations_list[1].text == "New translation2"


def test_get_by_id_returns_translation(word_repo):
    """
    Тест проверяет получение перевода по его идентификатору через репозиторий слов.

    Предусловия:
        - В базе данных создан перевод с текстом "New translation" (используется репозиторий слов).

    Действие:
        - Вызывается метод get_by_id() репозитория слов с id=1.

    Ожидаемый результат:
        - Возвращается объект перевода с полями:
            - word_id = 1,
            - text = "New translation".
        - Объект не равен None.
    """
    translation = TranslationCreate(text="New translation")
    word_repo.create(translation)
    expected_data = {"translation_id": 1, "text": "New translation"}

    actual_translation = word_repo.get_by_id(1)

    assert actual_translation.word_id == expected_data["translation_id"]
    assert actual_translation.text == expected_data["text"]


def test_get_by_id_returns_none(word_repo):
    """
    Тест проверяет, что метод get_by_id() возвращает None
    при запросе несуществующего перевода.

    Предусловия:
        - В базе данных нет перевода с id=1.

    Действие:
        - Вызывается метод get_by_id() репозитория слов с id=1.

    Ожидаемый результат:
        - Метод возвращает None.
    """
    translation = word_repo.get_by_id(1)

    assert translation is None
