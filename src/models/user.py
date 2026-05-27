from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseModel


class User(BaseModel):
    """A registered user of the vault."""

    __tablename__ = "user"

    # Required fields
    email: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    notes: Mapped[list["Note"]] = relationship(  # type: ignore
        "Note",
        back_populates="user",
        cascade="all, delete-orphan",
    )
