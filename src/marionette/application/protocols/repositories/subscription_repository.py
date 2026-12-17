import typing as t
from collections.abc import Sequence

from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.subscription import Subscription


class SubscriptionRepository(t.Protocol):
    def subscribe(self, follower_character_id: CharacterId, character_author_id: UserId, character_id: CharacterId) -> Subscription:
        """
        follower_character_id -- персонаж-подписчик
        character_author_id -- игрок-владелец персонажа, на которого подписываются
        character_id -- персонаж, на которого подписываются
        """
        ...
    async def unsubscribe(self, subscription: Subscription) -> None: ...

    async def get_subscription(self, follower_character_id: CharacterId, character_id: CharacterId) -> Subscription | None: ...

    async def get_subscriptions_by_follower_characters(self, character_ids: Sequence[CharacterId]) -> Sequence[Subscription]:
        """Подписки, где подписчик -- один из указанных персонажей."""
        ...
