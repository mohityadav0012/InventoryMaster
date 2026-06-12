import uuid
from datetime import datetime
from sqlalchemy import UUID, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.db.database import Base

class SystemHealth(Base):
    __tablename__ = "system_health"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
