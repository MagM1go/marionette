from marionette.application.protocols import SubscriptionRepository, Transaction
from marionette.application.protocols.types import CharacterId
from marionette.domain.exceptions import NotSubscribed


class UnsubscribeUseCase:
    def __init__(self, repository: SubscriptionRepository, transaction: Transaction) -> None:
        self._repository = repository
        self._transaction = transaction

    async def unsubscribe(self, follower_character_id: CharacterId, character_id: CharacterId) -> None:
        async with self._transaction:
            subscription = await self._repository.get_subscription(follower_character_id, character_id)
            if subscription is None:
                raise NotSubscribed()

            await self._repository.unsubscribe(subscription)
            await self._transaction.commit()
