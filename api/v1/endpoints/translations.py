from fastapi import APIRouter
from starlette import status

from api.dependencies import DatabaseDependency
from schemas.translation import TranslationCreate
from repositories.translation import TranslationRepository

router = APIRouter(prefix="/translations", tags=["translations"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def translation_create(data: TranslationCreate, session: DatabaseDependency):
    repo = TranslationRepository(session)
    translation = repo.create(data)
    return translation


@router.get("/list", status_code=status.HTTP_200_OK)
async def translation_list(session: DatabaseDependency):
    repo = TranslationRepository(session)
    translations = repo.list()
    return translations
