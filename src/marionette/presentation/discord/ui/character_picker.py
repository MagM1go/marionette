from collections.abc import Awaitable, Callable, Sequence

import hikari
import miru
from miru.context import ViewContext

from marionette.domain.entities.character import Character

CharacterPickerAction = Callable[[Character, Character], Awaitable[str]]


class OwnCharacterSelect(miru.TextSelect):
    def __init__(self, own_characters: Sequence[Character], owner_characters: Sequence[Character], prompt: str, action: CharacterPickerAction) -> None:
        super().__init__(options=[miru.SelectOption(label=character.name) for character in own_characters], placeholder="Ваш персонаж")
        self.own_characters = own_characters
        self.owner_characters = owner_characters
        self.prompt = prompt
        self.action = action

    async def callback(self, context: ViewContext) -> None:
        own_character = next(character for character in self.own_characters if character.name == self.values[0])
        view = TargetCharacterSelectView(own_character=own_character, owner_characters=self.owner_characters, action=self.action)
        await context.respond(self.prompt, components=view, flags=hikari.MessageFlag.EPHEMERAL)
        context.client.start_view(view)


class OwnCharacterSelectView(miru.View):
    def __init__(self, *, own_characters: Sequence[Character], owner_characters: Sequence[Character], prompt: str, action: CharacterPickerAction) -> None:
        super().__init__(timeout=120)
        self.add_item(OwnCharacterSelect(own_characters, owner_characters, prompt, action))


class TargetCharacterSelect(miru.TextSelect):
    def __init__(self, own_character: Character, owner_characters: Sequence[Character], action: CharacterPickerAction) -> None:
        super().__init__(
            options=[miru.SelectOption(label=character.name, value=str(character.id)) for character in owner_characters], placeholder="Персонаж игрока"
        )
        self.own_character = own_character
        self.owner_characters = owner_characters
        self.action = action

    async def callback(self, context: ViewContext) -> None:
        target_character = next(character for character in self.owner_characters if character.id == int(self.values[0]))
        text = await self.action(self.own_character, target_character)
        await context.respond(text, flags=hikari.MessageFlag.EPHEMERAL)


class TargetCharacterSelectView(miru.View):
    def __init__(self, *, own_character: Character, owner_characters: Sequence[Character], action: CharacterPickerAction) -> None:
        super().__init__(timeout=120)
        self.add_item(TargetCharacterSelect(own_character, owner_characters, action))
