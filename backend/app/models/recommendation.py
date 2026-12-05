from uuid import UUID, uuid4
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
class RecommendationRecord(Base):
    __tablename__ = 'recommendations'
    id: Mapped[UUID] = mapped_column(primary_key=True,default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey('projects.id',ondelete='CASCADE'),index=True)
    payload: Mapped[dict] = mapped_column(JSONB)
