from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Link(Base):
    __tablename__ = "links"

    id: Mapped[int] = mapped_column(primary_key=True)

    list_id: Mapped[int] = mapped_column(
        ForeignKey("lists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    url: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    points: Mapped[int] = mapped_column(
        default=0,
        nullable=False,
        index=True,
    )

    sensitivity: Mapped[str] = mapped_column(
        String(20),
        default="none",
        server_default="none",
        nullable=False,
    )

    ai_score: Mapped[int | None] = mapped_column(nullable=True)

    ai_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    verification_status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    verified_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    link_list = relationship(
        "LinkList",
        back_populates="links",
    )

    user = relationship(
        "User",
        foreign_keys=[user_id],
        backref="links",
    )

    verifier = relationship(
        "User",
        foreign_keys=[verified_by_id],
    )

    tag_relations = relationship(
        "LinkTag",
        back_populates="link",
        cascade="all, delete-orphan",
    )
