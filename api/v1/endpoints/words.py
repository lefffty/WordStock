from fastapi import APIRouter
from starlette import status

from api.dependencies import DatabaseDependency
from repositories.word import WordRepository
from schemas.word import WordCreate

router = APIRouter(prefix="/words", tags=["words"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def word_create(data: WordCreate, session: DatabaseDependency):
    repo = WordRepository(session)
    word = repo.create(data)
    return word


@router.get("/list", status_code=status.HTTP_200_OK)
async def word_list(session: DatabaseDependency):
    repo = WordRepository(session)
    words = repo.list()
    return words
