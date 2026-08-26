from tests.conftest import session

from src.models.translation import Translation
from src.models import Word
from src.models import Vocabulary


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
