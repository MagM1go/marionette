from sqlalchemy import BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from marionette.domain.entities.base import Base


class DisgiseWebhook(Base):
    __tablename__ = "disgise_webhooks"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column()
    channel_id: Mapped[int] = mapped_column(BigInteger, unique=True)
