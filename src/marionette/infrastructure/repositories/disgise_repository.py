from collections.abc import Sequence
from typing import override

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from marionette.application.protocols.repositories.disgise_repository import DisgiseRepository
from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_post import DisgisePost
from marionette.domain.entities.disgise_webhook import DisgiseWebhook


class SqlAlchemyDisgiseRepository(DisgiseRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def upsert(
        self,
        user_id: UserId,
        character_id: CharacterId | None,
        ic_trigger: str,
        character_name: str,
        character_icon_url: str | None,
    ) -> None:
        fields = {"character_id": character_id, "character_name": character_name, "character_icon_url": character_icon_url}
        stmt = (
            insert(Disgise)
            .values(user_id=user_id, ic_trigger=ic_trigger, **fields)
            .on_conflict_do_update(index_elements=[Disgise.user_id, Disgise.ic_trigger], set_=fields)
        )
        await self._session.execute(stmt)

    @override
    async def get_disgises_by_user_id(self, user_id: UserId) -> Sequence[Disgise]:
        result = await self._session.scalars(select(Disgise).where(Disgise.user_id == user_id))
        return result.all()

    @override
    async def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> bool:
        stmt = (
            insert(DisgisePost)
            .values(message_id=message_id, disgise_id=disgise_id, user_id=user_id)
            .on_conflict_do_nothing(index_elements=[DisgisePost.message_id])
            .returning(DisgisePost.message_id)
        )
        return await self._session.scalar(stmt) is not None

    @override
    async def increment_message_count(self, disgise_id: int) -> None:
        await self._session.execute(update(Disgise).where(Disgise.id == disgise_id).values(message_count=Disgise.message_count + 1))

    @override
    async def get_post(self, message_id: int) -> DisgisePost | None:
        return await self._session.get(DisgisePost, message_id)

    @override
    async def save_webhook(self, channel_id: int, url: str, replace_url: str | None) -> str:
        stmt = (
            insert(DisgiseWebhook)
            .values(channel_id=channel_id, url=url)
            .on_conflict_do_update(
                index_elements=[DisgiseWebhook.channel_id],
                set_={"url": url},
                where=DisgiseWebhook.url == replace_url,
            )
            .returning(DisgiseWebhook.url)
        )
        saved = await self._session.scalar(stmt)
        if saved is not None:
            return str(saved)

        # Another sender already stored a working webhook for this channel.
        result = await self._session.execute(select(DisgiseWebhook.url).where(DisgiseWebhook.channel_id == channel_id))
        return result.scalar_one()

    @override
    async def get_webhook_by_channel_id(self, channel_id: int) -> DisgiseWebhook | None:
        result = await self._session.execute(select(DisgiseWebhook).where(DisgiseWebhook.channel_id == channel_id))
        return result.scalar_one_or_none()
