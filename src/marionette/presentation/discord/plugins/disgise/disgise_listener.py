from collections.abc import Sequence
from contextlib import suppress

import crescent
import hikari

from marionette.application.protocols import DisgiseRepository, UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.bootstrap.config import config
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.disgise import Disgise
from marionette.presentation.discord.helpers import get_or_fetch_channel

plugin = crescent.Plugin[hikari.GatewayBot, CrescentContainer]()
inject_plugin = inject(lambda: plugin.model.dishka())


@plugin.include
@crescent.event
@inject_plugin
async def disgise_event(
    event: hikari.GuildMessageCreateEvent,
    disgise_repo: Inject[DisgiseRepository],
    usecase: Inject[DisgiseUseCase],
) -> None:
    if not event.is_human or not event.message.content:
        return

    channel = await get_or_fetch_channel(plugin.app.rest, plugin.app.cache, event.channel_id)
    if not isinstance(channel, hikari.GuildChannel) or channel.parent_id is None:
        return

    parent = await get_or_fetch_channel(plugin.app.rest, plugin.app.cache, channel.parent_id)
    if not isinstance(parent, hikari.GuildChannel):
        return

    if parent.parent_id is not None:
        parent = await get_or_fetch_channel(plugin.app.rest, plugin.app.cache, parent.parent_id)
        if not isinstance(parent, hikari.GuildChannel):
            return

    if parent.id not in config.discord.category.roleplay:
        return

    disgise = _match_disgise(event.message.content, await disgise_repo.get_disgises_by_user_id(UserId(event.author_id)))
    if disgise is None:
        return

    content = event.message.content.removeprefix(disgise.ic_trigger).lstrip()
    if not content:
        return

    webhook_id, webhook_token = await _get_or_create_webhook(event, disgise, disgise_repo, usecase)
    with suppress(hikari.NotFoundError, hikari.ForbiddenError):
        await event.app.rest.delete_message(event.channel_id, event.message_id)

    await event.app.rest.execute_webhook(
        webhook_id,
        webhook_token,
        content=content,
        username=disgise.character_name,
        avatar_url=disgise.character_icon_url or hikari.UNDEFINED,
    )
    await usecase.count_message(disgise.id)


def _match_disgise(content: str, disgises: Sequence[Disgise]) -> Disgise | None:
    return next(
        (disgise for disgise in sorted(disgises, key=lambda disgise: len(disgise.ic_trigger), reverse=True) if content.startswith(disgise.ic_trigger)),
        None,
    )


async def _get_or_create_webhook(
    event: hikari.GuildMessageCreateEvent,
    disgise: Disgise,
    disgise_repo: DisgiseRepository,
    usecase: DisgiseUseCase,
) -> tuple[int, str]:
    webhook = await disgise_repo.get_webhook_by_channel_id(event.channel_id)
    if webhook is not None:
        url = webhook.url
    else:
        created = await event.app.rest.create_webhook(
            channel=event.channel_id,
            name=disgise.character_name,
            avatar=disgise.character_icon_url or hikari.UNDEFINED,
        )
        url = f"https://discord.com/api/webhooks/{int(created.id)}/{created.token}"
        await usecase.register_webhook(event.channel_id, url)

    webhook_id, _, webhook_token = url.rstrip("/").rpartition("/")
    return int(webhook_id), webhook_token
