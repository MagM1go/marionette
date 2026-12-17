from marionette.application.protocols import SubscriptionRepository, Transaction
from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.exceptions import AlreadySubscribed


class SubscribeUseCase:
    def __init__(self, repository: SubscriptionRepository, transaction: Transaction) -> None:
        self._repository = repository
        self._transaction = transaction

    async def subscribe(self, follower_character_id: CharacterId, character_author_id: UserId, character_id: CharacterId) -> None:
        async with self._transaction:
            subscription = await self._repository.get_subscription(follower_character_id, character_id)
            if subscription is not None:
                raise AlreadySubscribed()

            self._repository.subscribe(follower_character_id=follower_character_id, character_author_id=character_author_id, character_id=character_id)
            await self._transaction.commit()
