from fastapi import APIRouter, HTTPException, status, Path

from src.api.dependencies import DatabaseDependency

from src.schemas.dictation import DictationCreate
from src.repositories.dictation import DictationRepository
from src.core.exceptions import NotFoundError, ValidationError

router = APIRouter(
    prefix="/dictation",
    tags=["dictation"],
)


@router.post(
    "", status_code=status.HTTP_201_CREATED, summary="Submits results of dictation"
)
async def dictation_submit(data: DictationCreate, session: DatabaseDependency):
    repo = DictationRepository(session)
    try:
        dictation = repo.create(data)
        return dictation
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/{dictation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deletes dictation entry",
)
async def dictation_delete(session: DatabaseDependency, dictation_id: int = Path(ge=1)):
    repo = DictationRepository(session)
    try:
        repo.delete(dictation_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
