from tests.conftest import session
from tests.factories.factories import create_vocabulary, create_word, create_translation

from models.entries import VocabularyEntry


def test_create_vocabulary_entry(session):
    """Тест: создание новой записи в словаре."""
    vocabulary = create_vocabulary(session)
    word = create_word(session)
    translation = create_translation(session)

    entry = VocabularyEntry(
        word_id=word.word_id,
        translation_id=translation.translation_id,
        vocabulary_id=vocabulary.vocabulary_id,
    )
    session.add(entry)
    session.commit()

    assert entry.entry_id is not None
