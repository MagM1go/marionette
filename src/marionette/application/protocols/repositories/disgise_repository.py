from collections.abc import Sequence
from typing import Protocol

from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_post import DisgisePost
from marionette.domain.entities.disgise_webhook import DisgiseWebhook


class DisgiseRepository(Protocol):
    async def upsert(
        self,
        user_id: UserId,
        character_id: CharacterId | None,
        ic_trigger: str,
        character_name: str,
        character_icon_url: str | None,
    ) -> None:
        """Создать или обновить маску по владельцу и триггеру, сохранив счётчик."""
        ...

    async def get_disgises_by_user_id(self, user_id: UserId) -> Sequence[Disgise]: ...

    async def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> bool:
        """Вернуть True, если пост зарегистрирован впервые."""
        ...

    async def increment_message_count(self, disgise_id: int) -> None: ...

    async def get_post(self, message_id: int) -> DisgisePost | None: ...

    async def save_webhook(self, channel_id: int, url: str, replace_url: str | None) -> str:
        """Заменить только устаревший URL и вернуть текущий URL канала."""
        ...

    async def get_webhook_by_channel_id(self, channel_id: int) -> DisgiseWebhook | None: ...
