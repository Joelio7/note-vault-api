from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseModel


class Note(BaseModel):
    """A note stored in the vault."""

    __tablename__ = "note"

    # Required fields
    content: Mapped[str] = mapped_column(String(10000), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="notes")  # type: ignore
