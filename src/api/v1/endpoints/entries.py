from fastapi import APIRouter, HTTPException, status, Path

from src.repositories.entries import VocabularyEntriesRepository
from src.schemas.entries import VocabularyEntryCreate, VocabularyEntryUpdate
from src.api.dependencies import DatabaseDependency
from src.core.exceptions import NotFoundError

router = APIRouter(
    prefix="/entries",
    tags=["entries"],
)


@router.post(
    "", status_code=status.HTTP_201_CREATED, summary="Creates new vocabulary entry"
)
async def entry_create(data: VocabularyEntryCreate, session: DatabaseDependency):
    repo = VocabularyEntriesRepository(session)
    try:
        entry = repo.create(data)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    return entry


@router.delete(
    "/{entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deletes vocabulary entry",
)
async def entry_delete(session: DatabaseDependency, entry_id: int = Path(ge=1)):
    repo = VocabularyEntriesRepository(session)
    try:
        repo.delete(entry_id)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.put(
    "/{entry_id}",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Updates vocabulary entry",
)
async def entry_update(
    data: VocabularyEntryUpdate, session: DatabaseDependency, entry_id: int = Path(ge=1)
):
    repo = VocabularyEntriesRepository(session)
    try:
        entry = repo.update(entry_id, data)
        return entry
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
