from collections.abc import Sequence
from typing import Protocol

from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_post import DisgisePost
from marionette.domain.entities.disgise_webhook import DisgiseWebhook


class DisgiseRepository(Protocol):
    def create(
        self,
        user_id: UserId,
        character_id: CharacterId | None,
        ic_trigger: str,
        character_name: str,
        character_icon_url: str | None,
    ) -> Disgise:
        """
        user_id -- владелец маски
        character_id -- персонаж, к которому привязана маска; None для кастомной
        ic_trigger -- триггер, с которого сообщение уходит от маски
        character_name -- имя маски для вебхука
        character_icon_url -- аватар маски для вебхука
        """
        ...

    async def get_by_id(self, disgise_id: int) -> Disgise | None: ...

    async def get_by_user_and_trigger(self, user_id: UserId, ic_trigger: str) -> Disgise | None: ...

    def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> DisgisePost: ...

    async def get_post(self, message_id: int) -> DisgisePost | None: ...

    async def get_disgises_by_user_id(self, user_id: UserId) -> Sequence[Disgise]: ...

    def create_webhook(self, channel_id: int, url: str) -> DisgiseWebhook: ...

    async def get_webhook_by_channel_id(self, channel_id: int) -> DisgiseWebhook | None: ...
