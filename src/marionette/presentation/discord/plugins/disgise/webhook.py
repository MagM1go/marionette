from collections.abc import Sequence
from contextlib import suppress
from urllib.parse import urlsplit

import hikari

from marionette.application.protocols import DisgiseRepository
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.domain.entities.disgise import Disgise

UNKNOWN_WEBHOOK = 10015


def parse_webhook_url(url: str) -> tuple[int, str]:
    _, webhook_id, token = urlsplit(url).path.rstrip("/").rsplit("/", 2)
    return int(webhook_id), token


async def _create_webhook(
    rest: hikari.api.RESTClient,
    channel_id: int,
    usecase: DisgiseUseCase,
    *,
    replace_url: str | None = None,
) -> str:
    created = await rest.create_webhook(channel=channel_id, name="Marionette")
    if not created.token:
        raise RuntimeError("Discord returned a webhook without a token")
    url = f"https://discord.com/api/webhooks/{int(created.id)}/{created.token}"
    saved = await usecase.register_webhook(channel_id, url, replace_url=replace_url)
    if saved != url:
        with suppress(hikari.NotFoundError, hikari.ForbiddenError):
            await rest.delete_webhook(created.id, token=created.token)
    return saved


async def send_as_disgise(
    rest: hikari.api.RESTClient,
    channel_id: int,
    thread_id: int | hikari.UndefinedType,
    disgise: Disgise,
    repo: DisgiseRepository,
    usecase: DisgiseUseCase,
    *,
    content: str,
    attachments: Sequence[hikari.Attachment] = (),
) -> hikari.Message:
    async def send(url: str) -> hikari.Message:
        webhook_id, token = parse_webhook_url(url)
        return await rest.execute_webhook(
            webhook_id,
            token,
            thread=thread_id,
            content=content or hikari.UNDEFINED,
            username=disgise.character_name,
            avatar_url=disgise.character_icon_url or hikari.UNDEFINED,
            attachments=attachments or hikari.UNDEFINED,
        )

    webhook = await repo.get_webhook_by_channel_id(channel_id)
    if webhook is None:
        return await send(await _create_webhook(rest, channel_id, usecase))

    try:
        return await send(webhook.url)
    except hikari.NotFoundError as error:
        # An attachment or thread can also return 404. Only replace a deleted webhook.
        if error.code != UNKNOWN_WEBHOOK:
            raise

    url = await _create_webhook(rest, channel_id, usecase, replace_url=webhook.url)
    return await send(url)
