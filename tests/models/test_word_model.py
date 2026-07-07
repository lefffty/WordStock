from tests.conftest import session

from models.word import Word


def test_create_word(session):
    """Тест: создание нового объекта слова."""
    word = Word(text="Test text")
    expected_word_text = "Test text"

    session.add(word)
    session.commit()

    assert word.word_id is not None
    assert word.text == expected_word_text
