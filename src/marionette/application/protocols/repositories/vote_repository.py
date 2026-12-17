from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from marionette.application.protocols.types import CharacterId, UserId
from marionette.domain.entities.character import Character
from marionette.domain.entities.vote import Vote, VoteSource


class VoteRepository(Protocol):
    """Хранилище голосов за персонажей."""

    def create(
        self,
        character_id: CharacterId,
        vote_time: datetime,
        voted_by: UserId,
        reputation: int = 1,
        source: VoteSource = VoteSource.COMMAND,
        perfomance_id: int | None = None,
        obtained: bool = False,
    ) -> Vote:
        """Создаёт запись о голосе за персонажа.

        Args:
            character_id: ID персонажа, за которого проголосовали.
            vote_time: Время голоса.
            voted_by: Discord ID пользователя, который проголосовал.
            reputation: Количество получаемой репутации.
            source: Источник голоса.
            perfomance_id: ID публикации (выступления), за которую отдан голос.
            obtained: Была ли выдана репутация за голос.
        """
        ...

    async def get_last_command_vote_by_character(self, character_id: CharacterId) -> Vote | None:
        """Последний голос из `/vote` по персонажу."""
        ...

    async def get_last_command_vote_by_voter(self, voted_by: UserId) -> Vote | None:
        """Последний голос из `/vote`, отданный игроком."""
        ...

    async def get_vote_by_voter_and_perfomance_id(self, voted_by: UserId, perfomance_id: int) -> Vote | None:
        """Возвращает голос пользователя за публикацию, если он уже существует."""
        ...

    async def get_not_obtained_perfomance_votes(self) -> Sequence[tuple[Character, Vote]]: ...
