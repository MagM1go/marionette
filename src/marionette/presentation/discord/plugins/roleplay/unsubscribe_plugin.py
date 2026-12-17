import crescent
import hikari

from marionette.application.protocols.types import CharacterId, UserId
from marionette.application.queries.characters import CharacterQueries
from marionette.application.usecases.unsubscribe_usecase import UnsubscribeUseCase
from marionette.bootstrap.config import config
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.character import Character
from marionette.domain.exceptions import HasNoCharacters, OwnerHasNoCharacters
from marionette.presentation.discord.presenters.unsubscribe_presenter import UnsubscribePresenter
from marionette.presentation.discord.ui.character_picker import OwnCharacterSelectView

plugin = crescent.Plugin[hikari.GatewayBot, CrescentContainer]()
inject_plugin = inject(lambda: plugin.model.dishka())


@plugin.include
@crescent.command(guild=config.discord.guild.main, name="unsubscribe", description="Перестать отслеживать автора.")
class UnsubscribeCommand:
    owner = crescent.option(hikari.User, "автор персонажа")

    @inject_plugin
    async def callback(self, ctx: crescent.Context, character_queries: Inject[CharacterQueries], usecase: Inject[UnsubscribeUseCase]) -> None:
        own_characters = await character_queries.get_user_characters(UserId(ctx.user.id))
        if not own_characters:
            raise HasNoCharacters()

        owner_characters = await character_queries.get_user_characters(UserId(self.owner.id))
        if not owner_characters:
            raise OwnerHasNoCharacters()

        async def action(own_character: Character, target_character: Character) -> str:
            await usecase.unsubscribe(CharacterId(own_character.id), CharacterId(target_character.id))
            return UnsubscribePresenter.present(target_character.name)

        view = OwnCharacterSelectView(
            own_characters=own_characters,
            owner_characters=owner_characters,
            prompt=UnsubscribePresenter.present_target_prompt(),
            action=action,
        )
        await ctx.respond(components=view, ephemeral=True)
        plugin.model.component_client.start_view(view)
