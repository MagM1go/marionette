import crescent
import hikari

from marionette.application.protocols import CharacterRepository
from marionette.application.protocols.types import CharacterId, UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.character import CharacterStatus
from marionette.domain.exceptions import CharacterNotActive, CharacterNotFound
from marionette.presentation.discord.plugins.disgise.disgise_group import create_group
from marionette.presentation.discord.presenters.disgise_presenter import DisgisePresenter

plugin = crescent.Plugin[hikari.GatewayBot, CrescentContainer]()
inject_plugin = inject(lambda: plugin.model.dishka())


@inject_plugin
async def _character_autocomplete(
    context: crescent.AutocompleteContext,
    _: hikari.AutocompleteInteractionOption,
    character_repo: Inject[CharacterRepository],
) -> list[tuple[str, str]]:
    characters = await character_repo.get_active_characters_by_user_id(UserId(context.user.id))
    return [(c.name, c.name) for c in characters]


@plugin.include
@create_group.child
@crescent.command(name="character", description="Создать маску, привязанную к персонажу")
class DisgiseCreateCharacter:
    character_name = crescent.option(str, "персонаж, к которому привязывается маска", autocomplete=_character_autocomplete)
    trigger = crescent.option(str, "триггер, с которого сообщение уйдёт от маски")
    name = crescent.option(str, "имя маски")
    icon = crescent.option(str, "ссылка на аватар маски")

    @inject_plugin
    async def callback(self, ctx: crescent.Context, character_repo: Inject[CharacterRepository], usecase: Inject[DisgiseUseCase]) -> None:
        character = await character_repo.get_by_user_id_and_name(UserId(ctx.user.id), self.character_name)
        if character is None:
            raise CharacterNotFound(self.character_name)
        if character.status != CharacterStatus.IS_ACTIVE:
            raise CharacterNotActive(self.character_name)

        await usecase.create(UserId(ctx.user.id), CharacterId(character.id), self.trigger, self.name, self.icon)
        await ctx.respond(DisgisePresenter.present_created(self.name.strip()), ephemeral=True)


@plugin.include
@create_group.child
@crescent.command(name="custom", description="Создать маску без привязки к персонажу")
class DisgiseCreateCustom:
    trigger = crescent.option(str, "триггер, с которого сообщение уйдёт от маски")
    name = crescent.option(str, "имя маски")
    icon = crescent.option(str, "ссылка на аватар маски")

    @inject_plugin
    async def callback(self, ctx: crescent.Context, usecase: Inject[DisgiseUseCase]) -> None:
        await usecase.create(UserId(ctx.user.id), None, self.trigger, self.name, self.icon)
        await ctx.respond(DisgisePresenter.present_created(self.name.strip()), ephemeral=True)
