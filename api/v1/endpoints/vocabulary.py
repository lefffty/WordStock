from fastapi import APIRouter, HTTPException, status, Path

from typing import List

from api.dependencies import DatabaseDependency
from repositories.vocabulary import VocabularyRepository
from schemas.vocabulary import (
    VocabularyList,
    VocabularyDetail,
    VocabularyCreate,
    VocabularyRename,
    VocabularyInitial,
)
from core.exceptions import NotFoundError, ValidationError

router = APIRouter(
    prefix="/vocabulary",
    tags=["vocabulary"],
)


@router.get(
    "/list", response_model=List[VocabularyList], status_code=status.HTTP_200_OK
)
async def vocabularies_list(session: DatabaseDependency):
    repo = VocabularyRepository(session)
    vocabularies = repo.list()
    return vocabularies


@router.get(
    "/{vocabulary_id}", response_model=VocabularyDetail, status_code=status.HTTP_200_OK
)
async def vocabulary_detail(
    session: DatabaseDependency, vocabulary_id: int = Path(ge=1)
):
    repo = VocabularyRepository(session)
    try:
        vocabulary = repo.get(vocabulary_id)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Словаря с id={vocabulary_id} не существует",
        )
    return vocabulary


@router.post("", response_model=VocabularyInitial, status_code=status.HTTP_201_CREATED)
async def vocabulary_create(session: DatabaseDependency, data: VocabularyCreate):
    repo = VocabularyRepository(session)
    try:
        vocabulary = repo.create(data)
        return vocabulary
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/{vocabulary_id}", status_code=status.HTTP_204_NO_CONTENT)
async def vocabulary_rename(
    data: VocabularyRename, session: DatabaseDependency, vocabulary_id: int = Path(ge=1)
):
    repo = VocabularyRepository(session)
    try:
        repo.rename(vocabulary_id, **data.model_dump())
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{vocabulary_id}", status_code=status.HTTP_204_NO_CONTENT)
async def vocabulary_delete(
    session: DatabaseDependency, vocabulary_id: int = Path(ge=1)
):
    repo = VocabularyRepository(session)
    try:
        repo.delete(vocabulary_id)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
