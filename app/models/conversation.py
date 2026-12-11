from datetime import datetime

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import (
    Boolean,
    ForeignKey,
    Integer,
    String, TIMESTAMP,
    Text,
    DateTime,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class Conversation(Base):

    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    equipment_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "equipment.id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )


    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    summary_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at = mapped_column(TIMESTAMP, default=datetime.utcnow)
    updated_at = mapped_column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)