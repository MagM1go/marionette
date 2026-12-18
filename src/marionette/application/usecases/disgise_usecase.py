from urllib.parse import urlsplit

from marionette.application.protocols.repositories.disgise_repository import DisgiseRepository
from marionette.application.protocols.transaction import Transaction
from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.exceptions import InvalidDisgiseIcon, InvalidDisgiseName, InvalidDisgiseTrigger


def _valid_icon_url(url: str) -> bool:
    try:
        parts = urlsplit(url)
        return parts.scheme in {"http", "https"} and bool(parts.hostname) and not any(c.isspace() for c in url)
    except ValueError:
        return False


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
        trigger = ic_trigger.strip()
        name = character_name.strip()
        icon = character_icon_url.strip() if character_icon_url is not None else None
        if not trigger or len(trigger) > 255:
            raise InvalidDisgiseTrigger
        if not name or len(name) > 80:
            raise InvalidDisgiseName
        if icon is not None and (len(icon) > 255 or not _valid_icon_url(icon)):
            raise InvalidDisgiseIcon

        async with self._transaction:
            await self._repository.upsert(user_id, character_id, trigger, name, icon)
            await self._transaction.commit()

    async def register_webhook(self, channel_id: int, url: str, *, replace_url: str | None = None) -> str:
        async with self._transaction:
            saved = await self._repository.save_webhook(channel_id, url, replace_url)
            await self._transaction.commit()
            return saved

    async def count_message(self, disgise_id: int) -> None:
        async with self._transaction:
            await self._repository.increment_message_count(disgise_id)
            await self._transaction.commit()

    async def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> None:
        async with self._transaction:
            if await self._repository.register_post(message_id, disgise_id, user_id):
                await self._repository.increment_message_count(disgise_id)
            await self._transaction.commit()
