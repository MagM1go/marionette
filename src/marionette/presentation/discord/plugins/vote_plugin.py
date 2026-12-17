from datetime import UTC, datetime

import crescent
import hikari

from marionette.application.protocols.types import CharacterId, UserId
from marionette.application.queries.characters import CharacterQueries
from marionette.application.usecases.vote.vote_usecase import VoteUseCase
from marionette.bootstrap.config import config
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.character import Character
from marionette.domain.exceptions import CanNotVoteYourself, HasNoCharacters, OwnerHasNoCharacters
from marionette.presentation.discord.presenters.vote_presenter import VotePresenter
from marionette.presentation.discord.ui.character_picker import OwnCharacterSelectView

plugin = crescent.Plugin[hikari.GatewayBot, CrescentContainer]()


@plugin.include
@crescent.command(
    guild=config.discord.guild.main,
    name="vote",
    description="Отдать свой голос кому-либо (раз в 24 часа)",
)
class VoteCommand:
    owner = crescent.option(hikari.User, "игрок, за персонажа которого голосуете")

    @inject(lambda: plugin.model.dishka())
    async def callback(self, ctx: crescent.Context, usecase: Inject[VoteUseCase], query: Inject[CharacterQueries]) -> None:
        if ctx.user.id == self.owner.id:
            raise CanNotVoteYourself()

        own_characters = await query.get_user_characters(UserId(ctx.user.id))
        if not own_characters:
            raise HasNoCharacters()

        owner_characters = await query.get_user_characters(UserId(self.owner.id))
        if not owner_characters:
            raise OwnerHasNoCharacters()

        async def action(own_character: Character, target_character: Character) -> str:
            await usecase.vote_for(
                voted_by=UserId(ctx.user.id),
                subscriber_character_id=CharacterId(own_character.id),
                user_id=UserId(self.owner.id),
                character_name=target_character.name,
                now=datetime.now(UTC),
            )
            return VotePresenter.present(target_character.name)

        view = OwnCharacterSelectView(
            own_characters=own_characters,
            owner_characters=owner_characters,
            prompt=VotePresenter.present_target_prompt(),
            action=action,
        )
        await ctx.respond(components=view, ephemeral=True)
        plugin.model.component_client.start_view(view)
