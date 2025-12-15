from sqlalchemy.orm import declarative_base
from sqlalchemy import MetaData

from app.core.config import settings


Base = declarative_base(metadata=MetaData(schema=settings.POSTGRES_SCHEMA))
