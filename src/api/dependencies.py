from sqlalchemy.orm import Session
from fastapi import Depends

from typing import Annotated

from src.core.db import get_session

DatabaseDependency = Annotated[Session, Depends(get_session)]
