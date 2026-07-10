from fastapi import APIRouter
from starlette import status

from typing import List

from api.dependencies import DatabaseDependency
from schemas.translation import TranslationCreate, TranslationListItem
from repositories.translation import TranslationRepository

router = APIRouter(prefix="/translations", tags=["translations"])


@router.post(
    "", status_code=status.HTTP_201_CREATED, response_model=TranslationListItem
)
async def translation_create(data: TranslationCreate, session: DatabaseDependency):
    repo = TranslationRepository(session)
    translation = repo.create(data)
    return translation


@router.get(
    "/list", status_code=status.HTTP_200_OK, response_model=List[TranslationListItem]
)
async def translation_list(session: DatabaseDependency):
    repo = TranslationRepository(session)
    translations = repo.list()
    return translations
