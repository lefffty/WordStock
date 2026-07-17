from fastapi import APIRouter
from starlette import status

from typing import List

from src.api.dependencies import DatabaseDependency
from src.repositories.word import WordRepository
from src.schemas.word import WordCreate, WordListItem

router = APIRouter(prefix="/words", tags=["words"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=WordListItem)
async def word_create(data: WordCreate, session: DatabaseDependency):
    repo = WordRepository(session)
    word = repo.create(data)
    return word


@router.get("/list", status_code=status.HTTP_200_OK, response_model=List[WordListItem])
async def word_list(session: DatabaseDependency):
    repo = WordRepository(session)
    words = repo.list()
    return words
