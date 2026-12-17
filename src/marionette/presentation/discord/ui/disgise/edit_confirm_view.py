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
        self.correction_message_id = correction_message_id
        self.confirmation_message_id: int | None = None

    @miru.button(emoji="✅", style=hikari.ButtonStyle.SUCCESS)
    async def confirm(self, context: miru.ViewContext, _: miru.Button) -> None:
        if context.user.id != self.author_id:
            return

        await self.rest.edit_webhook_message(
            self.webhook_id,
            self.webhook_token,
            message=self.post_message_id,
            thread=self.thread_id,
            content=self.new_content,
        )
        with suppress(hikari.NotFoundError, hikari.ForbiddenError):
            await self.rest.delete_message(self.channel_id, self.correction_message_id)
        with suppress(hikari.NotFoundError, hikari.ForbiddenError):
            await self.rest.delete_message(self.channel_id, context.message.id)
        self.stop()

    @miru.button(emoji="❌", style=hikari.ButtonStyle.DANGER)
    async def decline(self, context: miru.ViewContext, _: miru.Button) -> None:
        if context.user.id != self.author_id:
            return

        with suppress(hikari.NotFoundError, hikari.ForbiddenError):
            await self.rest.delete_message(self.channel_id, context.message.id)
        self.stop()

    async def on_timeout(self) -> None:
        if self.confirmation_message_id is None:
            return

        with suppress(hikari.NotFoundError, hikari.ForbiddenError):
            await self.rest.delete_message(self.channel_id, self.confirmation_message_id)
