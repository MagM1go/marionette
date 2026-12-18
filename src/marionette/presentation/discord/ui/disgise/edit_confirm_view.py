from collections.abc import Sequence
from contextlib import suppress

import hikari
import miru


class EditConfirmView(miru.View):
    def __init__(
        self,
        *,
        rest: hikari.api.RESTClient,
        channel_id: int,
        author_id: int,
        webhook_id: int,
        webhook_token: str,
        thread_id: int | hikari.UndefinedType,
        post_message_id: int,
        new_content: str,
        correction_message_id: int,
        new_attachments: Sequence[hikari.Attachment] = (),
    ) -> None:
        super().__init__(timeout=10)
        self.rest = rest
        self.channel_id = channel_id
        self.author_id = author_id
        self.webhook_id = webhook_id
        self.webhook_token = webhook_token
        self.thread_id = thread_id
        self.post_message_id = post_message_id
        self.new_content = new_content
        self.new_attachments = new_attachments
        self.correction_message_id = correction_message_id
        self.confirmation_message_id: int | None = None
        self._handled = False

    async def view_check(self, context: miru.ViewContext, /) -> bool:
        if context.user.id != self.author_id:
            await context.respond("Изменить сообщение может только автор.", flags=hikari.MessageFlag.EPHEMERAL)
            return False
        if self._handled:
            await context.defer()
            return False
        self._handled = True
        return True

    async def _delete(self, message_id: int) -> None:
        with suppress(hikari.NotFoundError, hikari.ForbiddenError):
            await self.rest.delete_message(self.channel_id, message_id)

    async def _attachments(self) -> list[hikari.Attachment | hikari.URL] | hikari.UndefinedType:
        if not self.new_attachments:
            return hikari.UNDEFINED

        current = await self.rest.fetch_webhook_message(self.webhook_id, self.webhook_token, self.post_message_id, thread=self.thread_id)
        # On edit Hikari treats Attachment as an existing file ID and URL as a new upload.
        uploads = [hikari.URL(file.url, filename=file.filename) for file in self.new_attachments]
        return [*current.attachments, *uploads]

    @miru.button(emoji="✅", style=hikari.ButtonStyle.SUCCESS)
    async def confirm(self, context: miru.ViewContext, _: miru.Button) -> None:
        await context.defer()
        self.stop()
        try:
            await self.rest.edit_webhook_message(
                self.webhook_id,
                self.webhook_token,
                message=self.post_message_id,
                thread=self.thread_id,
                content=self.new_content,
                attachments=await self._attachments(),
            )
        except hikari.NotFoundError, hikari.ForbiddenError, hikari.BadRequestError:
            await context.respond("Не удалось изменить пост. Сообщение с правкой сохранено.", flags=hikari.MessageFlag.EPHEMERAL)
        else:
            await self._delete(self.correction_message_id)
        finally:
            await self._delete(context.message.id)

    @miru.button(emoji="❌", style=hikari.ButtonStyle.DANGER)
    async def decline(self, context: miru.ViewContext, _: miru.Button) -> None:
        await context.defer()
        self.stop()
        await self._delete(context.message.id)

    async def on_timeout(self) -> None:
        if self.confirmation_message_id is not None:
            await self._delete(self.confirmation_message_id)
