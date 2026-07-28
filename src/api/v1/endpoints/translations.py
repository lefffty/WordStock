from fastapi import APIRouter, HTTPException
from starlette import status

from typing import List

from src.core.exceptions import UniqueConstraintError
from src.api.dependencies import DatabaseDependency
from src.schemas.translation import TranslationCreate, TranslationListItem
from src.repositories.translation import TranslationRepository

router = APIRouter(prefix="/translations", tags=["translations"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=TranslationListItem,
    summary="Creates new translation record",
)
async def translation_create(data: TranslationCreate, session: DatabaseDependency):
    repo = TranslationRepository(session)
    try:
        translation = repo.create(data)
        return translation
    except UniqueConstraintError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "/list",
    status_code=status.HTTP_200_OK,
    response_model=List[TranslationListItem],
    summary="Returns list of translations",
)
async def translation_list(session: DatabaseDependency):
    repo = TranslationRepository(session)
    translations = repo.list()
    return translations
