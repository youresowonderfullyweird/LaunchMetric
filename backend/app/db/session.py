from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import get_settings
@lru_cache
def factory():
    return sessionmaker(bind=create_engine(get_settings().database_url,pool_pre_ping=True),expire_on_commit=False)
def get_db():
    with factory()() as session:
        yield session
