from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio.session import AsyncSession

from marionette.application.protocols.repositories.subscription_repository import SubscriptionRepository
from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.subscription import Subscription


class SqlAlchemySubscriptionRepository(SubscriptionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def subscribe(self, follower_character_id: CharacterId, character_author_id: UserId, character_id: CharacterId) -> Subscription:
        subscription = Subscription(
            follower_character_id=follower_character_id,
            character_author_id=character_author_id,
            character_id=character_id,
            followed_at=datetime.now(UTC),
        )
        self._session.add(subscription)
        return subscription

    async def unsubscribe(self, subscription: Subscription) -> None:
        await self._session.delete(subscription)

    async def get_subscription(self, follower_character_id: CharacterId, character_id: CharacterId) -> Subscription | None:
        stmt = select(Subscription).where(Subscription.follower_character_id == follower_character_id, Subscription.character_id == character_id)
        return await self._session.scalar(stmt)  # type: ignore[no-any-return]

    async def get_subscriptions_by_follower_characters(self, character_ids: Sequence[CharacterId]) -> Sequence[Subscription]:
        stmt = select(Subscription).where(Subscription.follower_character_id.in_(character_ids))
        result = await self._session.scalars(stmt)
        return result.all()
