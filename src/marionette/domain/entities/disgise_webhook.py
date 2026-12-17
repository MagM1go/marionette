from sqlalchemy.orm import Mapped, mapped_column

from marionette.domain.entities.base import Base


class DisgiseWebhook(Base):
    __tablename__ = "disgise_webhooks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column()
    channel_id: Mapped[int] = mapped_column(unique=True)
