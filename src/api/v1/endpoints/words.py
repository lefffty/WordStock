from fastapi import APIRouter, HTTPException
from starlette import status

from typing import List

from src.core.exceptions import UniqueConstraintError
from src.api.dependencies import DatabaseDependency
from src.repositories.word import WordRepository
from src.schemas.word import WordCreate, WordListItem

router = APIRouter(prefix="/words", tags=["words"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=WordListItem,
    summary="Creates new word record",
)
async def word_create(data: WordCreate, session: DatabaseDependency):
    repo = WordRepository(session)
    try:
        word = repo.create(data)
        return word
    except UniqueConstraintError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "/list",
    status_code=status.HTTP_200_OK,
    response_model=List[WordListItem],
    summary="Returns list of words",
)
async def word_list(session: DatabaseDependency):
    repo = WordRepository(session)
    words = repo.list()
    return words
