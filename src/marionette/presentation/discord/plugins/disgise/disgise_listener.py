from collections.abc import Sequence
from contextlib import suppress
from urllib.parse import urlsplit

import crescent
import hikari

from marionette.application.protocols import DisgiseRepository, UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.disgise import Disgise
from marionette.presentation.discord.helpers import get_or_fetch_channel
from marionette.presentation.discord.presenters.disgise_presenter import DisgisePresenter
from marionette.presentation.discord.ui.disgise.edit_confirm_view import EditConfirmView

WEBHOOK_CONTENT_LIMIT = 2000
QUOTE_LENGTH = 50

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
    if not isinstance(channel, hikari.GuildChannel):
        return

    if isinstance(channel, hikari.GuildThreadChannel) and channel.parent_id is not None:
        webhook_channel_id = channel.parent_id
        thread_id: int | hikari.UndefinedType = event.channel_id
    else:
        webhook_channel_id = event.channel_id
        thread_id = hikari.UNDEFINED

    disgise = _match_disgise(event.message.content, await disgise_repo.get_disgises_by_user_id(UserId(event.author_id)))
    if disgise is not None:
        await _post_as_disgise(event, webhook_channel_id, thread_id, disgise, disgise_repo, usecase)
        return

    await _maybe_edit_post(event, webhook_channel_id, thread_id, disgise_repo)


async def _post_as_disgise(
    event: hikari.GuildMessageCreateEvent,
    webhook_channel_id: int,
    thread_id: int | hikari.UndefinedType,
    disgise: Disgise,
    disgise_repo: DisgiseRepository,
    usecase: DisgiseUseCase,
) -> None:
    if event.message.content is None:
        return

    content = event.message.content.removeprefix(disgise.ic_trigger).lstrip()
    if not content:
        return

    quote_block = _quote_block(await _referenced_message(event))
    attachments = [attachment.url for attachment in event.message.attachments] or hikari.UNDEFINED

    webhook_id, webhook_token = await _get_or_create_webhook(event.app.rest, webhook_channel_id, disgise, disgise_repo, usecase)
    with suppress(hikari.NotFoundError, hikari.ForbiddenError):
        await event.app.rest.delete_message(event.channel_id, event.message_id)

    if quote_block and len(quote_block) + len(content) > WEBHOOK_CONTENT_LIMIT:
        await event.app.rest.execute_webhook(
            webhook_id,
            webhook_token,
            thread=thread_id,
            content=quote_block.rstrip("\n"),
            username=disgise.character_name,
            avatar_url=disgise.character_icon_url or hikari.UNDEFINED,
        )
        text = content
    else:
        text = f"{quote_block}{content}"

    sent = await event.app.rest.execute_webhook(
        webhook_id,
        webhook_token,
        thread=thread_id,
        content=text,
        username=disgise.character_name,
        avatar_url=disgise.character_icon_url or hikari.UNDEFINED,
        attachments=attachments,
    )
    await usecase.register_post(sent.id, disgise.id, UserId(event.author_id))
    await usecase.count_message(disgise.id)


async def _maybe_edit_post(
    event: hikari.GuildMessageCreateEvent,
    webhook_channel_id: int,
    thread_id: int | hikari.UndefinedType,
    disgise_repo: DisgiseRepository,
) -> None:
    if not event.message.content:
        return

    referenced = event.message.referenced_message
    if referenced is None or referenced.webhook_id is None:
        return

    post = await disgise_repo.get_post(referenced.id)
    if post is None or post.user_id != event.author_id:
        return

    webhook = await disgise_repo.get_webhook_by_channel_id(webhook_channel_id)
    if webhook is None:
        return

    webhook_id, webhook_token = _parse_webhook_url(webhook.url)

    view = EditConfirmView(
        rest=event.app.rest,
        channel_id=event.channel_id,
        author_id=event.author_id,
        webhook_id=webhook_id,
        webhook_token=webhook_token,
        thread_id=thread_id,
        post_message_id=referenced.id,
        new_content=event.message.content,
        correction_message_id=event.message_id,
    )
    confirmation = await event.app.rest.create_message(
        channel=event.channel_id,
        content=DisgisePresenter.present_edit_confirm(),
        reply=event.message_id,
        mentions_reply=False,
        components=view,
    )
    view.confirmation_message_id = confirmation.id
    plugin.model.component_client.start_view(view)


async def _referenced_message(event: hikari.GuildMessageCreateEvent) -> hikari.PartialMessage | None:
    if event.message.referenced_message is not None:
        return event.message.referenced_message

    reference = event.message.message_reference
    if reference is None or reference.id is None:
        return None

    with suppress(hikari.NotFoundError, hikari.ForbiddenError):
        return await event.app.rest.fetch_message(event.channel_id, reference.id)
        
    return None


def _quote_block(referenced: hikari.PartialMessage | None) -> str:
    if referenced is None or not referenced.content:
        return ""

    text = " ".join(referenced.content.split())
    quote = text[:QUOTE_LENGTH] + ("…" if len(text) > QUOTE_LENGTH else "")
    return f"> {quote}\n"


def _match_disgise(content: str, disgises: Sequence[Disgise]) -> Disgise | None:
    return next(
        (disgise for disgise in sorted(disgises, key=lambda disgise: len(disgise.ic_trigger), reverse=True) if content.startswith(disgise.ic_trigger)),
        None,
    )


def _parse_webhook_url(url: str) -> tuple[int, str]:
    _, webhook_id, token = urlsplit(url).path.rstrip("/").rsplit("/", 2)
    return int(webhook_id), token


async def _get_or_create_webhook(
    rest: hikari.api.RESTClient,
    webhook_channel_id: int,
    disgise: Disgise,
    disgise_repo: DisgiseRepository,
    usecase: DisgiseUseCase,
) -> tuple[int, str]:
    webhook = await disgise_repo.get_webhook_by_channel_id(webhook_channel_id)
    if webhook is not None:
        url = webhook.url
    else:
        created = await rest.create_webhook(
            channel=webhook_channel_id,
            name=disgise.character_name,
            avatar=disgise.character_icon_url or hikari.UNDEFINED,
        )
        url = f"https://discord.com/api/webhooks/{int(created.id)}/{created.token}"
        await usecase.register_webhook(webhook_channel_id, url)

    return _parse_webhook_url(url)
