from marionette.application.protocols.repositories.disgise_repository import DisgiseRepository
from marionette.application.protocols.transaction import Transaction
from marionette.application.protocols.types import CharacterId, UserId


class DisgiseUseCase:
    def __init__(self, repository: DisgiseRepository, transaction: Transaction) -> None:
        self._repository = repository
        self._transaction = transaction

    async def create(
        self,
        user_id: UserId,
        character_id: CharacterId | None,
        ic_trigger: str,
        character_name: str,
        character_icon_url: str | None,
    ) -> None:
        async with self._transaction:
            disgise = await self._repository.get_by_user_and_trigger(user_id, ic_trigger)
            if disgise is None:
                self._repository.create(
                    user_id=user_id,
                    character_id=character_id,
                    ic_trigger=ic_trigger,
                    character_name=character_name,
                    character_icon_url=character_icon_url,
                )
            else:
                disgise.character_id = character_id
                disgise.character_name = character_name
                disgise.character_icon_url = character_icon_url

            await self._transaction.commit()

    async def register_webhook(self, channel_id: int, url: str) -> None:
        async with self._transaction:
            webhook = await self._repository.get_webhook_by_channel_id(channel_id)
            if webhook is None:
                self._repository.create_webhook(channel_id=channel_id, url=url)

            await self._transaction.commit()

    async def count_message(self, disgise_id: int) -> None:
        async with self._transaction:
            disgise = await self._repository.get_by_id(disgise_id)
            if disgise is not None:
                disgise.message_count += 1

            await self._transaction.commit()

    async def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> None:
        async with self._transaction:
            if await self._repository.get_post(message_id) is None:
                self._repository.register_post(message_id=message_id, disgise_id=disgise_id, user_id=user_id)

            await self._transaction.commit()
