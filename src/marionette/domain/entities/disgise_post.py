from sqlalchemy import BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from marionette.domain.entities.base import Base


class DisgisePost(Base):
    __tablename__ = "disgise_posts"

    message_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    disgise_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("character_disgises.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(BigInteger)
