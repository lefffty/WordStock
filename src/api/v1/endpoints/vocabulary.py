from fastapi import APIRouter, HTTPException, status, Path, File, UploadFile

from typing import List

from src.api.dependencies import DatabaseDependency

from src.repositories.vocabulary import VocabularyRepository
from src.services.vocabulary import VocabularyService

from src.schemas.vocabulary import (
    VocabularyList,
    VocabularyDetail,
    VocabularyCreate,
    VocabularyRename,
    VocabularyInitial,
    VocabularyLoadReport,
    VocabularyImportReport,
)

from src.core.exceptions import NotFoundError, ValidationError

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
            detail=str(e),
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


@router.post(
    "/{vocabulary_id}/import",
    status_code=status.HTTP_201_CREATED,
    response_model=VocabularyImportReport,
)
async def vocabulary_import(
    session: DatabaseDependency,
    vocabulary_id: int = Path(ge=1),
    file: UploadFile = File(...),
):
    repo = VocabularyRepository(session)
    service = VocabularyService(repo)
    try:
        return await service.import_vocabulary(vocabulary_id, file)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.post(
    "/load",
    status_code=status.HTTP_201_CREATED,
    response_model=VocabularyLoadReport,
)
async def vocabulary_load(
    session: DatabaseDependency,
    file: UploadFile = File(...),
):
    repo = VocabularyRepository(session)
    service = VocabularyService(repo)
    try:
        return await service.load_vocabulary(file)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
