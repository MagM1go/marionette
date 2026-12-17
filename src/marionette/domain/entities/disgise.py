from sqlalchemy import BigInteger, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from marionette.domain.entities.base import Base


class Disgise(Base):
    __tablename__ = "character_disgises"
    __table_args__ = (UniqueConstraint("user_id", "ic_trigger", name="uq_disgises_user_trigger"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    character_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("characters.id", ondelete="CASCADE"), nullable=True)
    character_name: Mapped[str] = mapped_column()
    character_icon_url: Mapped[str | None] = mapped_column(server_default=None, nullable=True)
    message_count: Mapped[int] = mapped_column(default=0)
    ic_trigger: Mapped[str] = mapped_column()
