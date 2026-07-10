from tests.conftest import session

from models.translation import Translation
from models.word import Word
from models.vocabulary import Vocabulary
from models.entries import VocabularyEntry


def create_vocabulary(session, name="vocabulary"):
    vocabulary = Vocabulary(name=name)
    session.add(vocabulary)
    session.commit()
    return vocabulary


def create_word(session, text="word"):
    word = Word(text=text)
    session.add(word)
    session.commit()
    return word


def create_translation(session, text="translation"):
    translation = Translation(text=text)
    session.add(translation)
    session.commit()
    return translation


def create_entry(session, vocabulary=None, word=None, translation=None):
    if vocabulary is None:
        vocabulary = create_vocabulary(session)
    if word is None:
        word = create_word(session)
    if translation is None:
        translation = create_translation(session)

    entry = VocabularyEntry(
        vocabulary_id=vocabulary.vocabulary_id,
        word_id=word.word_id,
        translation_id=translation.translation_id,
    )
    session.add(entry)
    session.commit()
    return entry
