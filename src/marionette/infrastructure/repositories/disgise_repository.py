from collections.abc import Sequence
import typing as t

from sqlalchemy import select
from sqlalchemy.ext.asyncio.session import AsyncSession

from marionette.application.protocols.repositories.disgise_repository import DisgiseRepository
from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_post import DisgisePost
from marionette.domain.entities.disgise_webhook import DisgiseWebhook


class SqlAlchemyDisgiseRepository(DisgiseRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @t.override
    def create(
        self,
        user_id: UserId,
        character_id: CharacterId | None,
        ic_trigger: str,
        character_name: str,
        character_icon_url: str | None,
    ) -> Disgise:
        disgise = Disgise(
            user_id=user_id,
            character_id=character_id,
            ic_trigger=ic_trigger,
            character_name=character_name,
            character_icon_url=character_icon_url,
            message_count=0,
        )
        self._session.add(disgise)
        return disgise

    @t.override
    async def get_by_id(self, disgise_id: int) -> Disgise | None:
        stmt = select(Disgise).where(Disgise.id == disgise_id)
        return await self._session.scalar(stmt)  # type: ignore[no-any-return]

    @t.override
    async def get_by_user_and_trigger(self, user_id: UserId, ic_trigger: str) -> Disgise | None:
        stmt = select(Disgise).where(Disgise.user_id == user_id, Disgise.ic_trigger == ic_trigger)
        return await self._session.scalar(stmt)  # type: ignore[no-any-return]

    @t.override
    async def get_disgises_by_user_id(self, user_id: UserId) -> Sequence[Disgise]:
        stmt = select(Disgise).where(Disgise.user_id == user_id)
        result = await self._session.scalars(stmt)
        return result.all()

    @t.override
    def create_webhook(self, channel_id: int, url: str) -> DisgiseWebhook:
        webhook = DisgiseWebhook(channel_id=channel_id, url=url)
        self._session.add(webhook)
        return webhook

    @t.override
    def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> DisgisePost:
        post = DisgisePost(message_id=message_id, disgise_id=disgise_id, user_id=user_id)
        self._session.add(post)
        return post

    @t.override
    async def get_post(self, message_id: int) -> DisgisePost | None:
        stmt = select(DisgisePost).where(DisgisePost.message_id == message_id)
        return await self._session.scalar(stmt)  # type: ignore[no-any-return]

    @t.override
    async def get_webhook_by_channel_id(self, channel_id: int) -> DisgiseWebhook | None:
        stmt = select(DisgiseWebhook).where(DisgiseWebhook.channel_id == channel_id)
        return await self._session.scalar(stmt)  # type: ignore[no-any-return]
