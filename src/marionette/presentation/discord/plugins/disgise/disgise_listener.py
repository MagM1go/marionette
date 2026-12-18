from collections.abc import Sequence
from contextlib import suppress

import crescent
import hikari

from marionette.application.protocols import DisgiseRepository, UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.disgise import Disgise
from marionette.presentation.discord.helpers import get_or_fetch_channel
from marionette.presentation.discord.plugins.disgise.webhook import parse_webhook_url, send_as_disgise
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

    disgises = await disgise_repo.get_disgises_by_user_id(UserId(event.author_id))
    disgise = _match_disgise(event.message.content, disgises)
    if disgise is None and event.message.referenced_message is None and event.message.message_reference is None:
        return

    channel = plugin.app.cache.get_thread(event.channel_id) or await get_or_fetch_channel(plugin.app.rest, plugin.app.cache, event.channel_id)
    if not isinstance(channel, hikari.GuildChannel):
        return

    if isinstance(channel, hikari.GuildThreadChannel) and channel.parent_id is not None:
        webhook_channel_id = channel.parent_id
        thread_id: int | hikari.UndefinedType = event.channel_id
    else:
        webhook_channel_id = event.channel_id
        thread_id = hikari.UNDEFINED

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
    if not content and not event.message.attachments:
        return

    quote_block = _quote_block(await _referenced_message(event))

    if quote_block and len(quote_block) + len(content) > WEBHOOK_CONTENT_LIMIT:
        await send_as_disgise(event.app.rest, webhook_channel_id, thread_id, disgise, disgise_repo, usecase, content=quote_block.rstrip())
    else:
        content = quote_block + content

    sent = await send_as_disgise(
        event.app.rest,
        webhook_channel_id,
        thread_id,
        disgise,
        disgise_repo,
        usecase,
        content=content,
        attachments=event.message.attachments,
    )
    await usecase.register_post(sent.id, disgise.id, UserId(event.author_id))

    # Hikari streams attachments from the original message during execute_webhook.
    with suppress(hikari.NotFoundError, hikari.ForbiddenError):
        await event.app.rest.delete_message(event.channel_id, event.message_id)


async def _maybe_edit_post(
    event: hikari.GuildMessageCreateEvent,
    webhook_channel_id: int,
    thread_id: int | hikari.UndefinedType,
    disgise_repo: DisgiseRepository,
) -> None:
    if not event.message.content:
        return

    referenced = await _referenced_message(event)
    if referenced is None or not referenced.webhook_id:
        return

    post = await disgise_repo.get_post(referenced.id)
    if post is None or post.user_id != event.author_id:
        return

    webhook = await disgise_repo.get_webhook_by_channel_id(webhook_channel_id)
    if webhook is None:
        return

    webhook_id, webhook_token = parse_webhook_url(webhook.url)
    if referenced.webhook_id != webhook_id:
        return

    view = EditConfirmView(
        rest=event.app.rest,
        channel_id=event.channel_id,
        author_id=event.author_id,
        webhook_id=webhook_id,
        webhook_token=webhook_token,
        thread_id=thread_id,
        post_message_id=referenced.id,
        new_content=event.message.content,
        new_attachments=event.message.attachments,
        correction_message_id=event.message_id,
    )
    confirmation = await event.app.rest.create_message(
        channel=event.channel_id,
        content=DisgisePresenter.present_edit_confirm(has_attachments=bool(event.message.attachments)),
        reply=event.message_id,
        mentions_reply=False,
        components=view,
    )
    view.confirmation_message_id = confirmation.id
    plugin.model.component_client.start_view(view, bind_to=confirmation.id)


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
    matches = (disgise for disgise in disgises if disgise.ic_trigger.strip() and content.startswith(disgise.ic_trigger))
    return max(matches, key=lambda disgise: len(disgise.ic_trigger), default=None)
