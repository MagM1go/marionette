from unittest.mock import AsyncMock, Mock, patch

import hikari
import pytest

from marionette.application.protocols import UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.domain.entities.disgise import Disgise
from marionette.presentation.discord.plugins.disgise import disgise_listener
from tests.fakes import FakeDisgiseRepository, FakeTransaction


@pytest.mark.asyncio
async def test_created_and_reused_webhook_return_numeric_id_and_token(fake_transaction: FakeTransaction) -> None:
    repo = FakeDisgiseRepository()
    usecase = DisgiseUseCase(repo, fake_transaction)
    rest = AsyncMock()
    rest.create_webhook.return_value = Mock(id=1583269721573171200, token="test-token")
    disgise = Disgise(character_name="Airi", character_icon_url=None)

    created = await disgise_listener._get_or_create_webhook(rest, 555, disgise, repo, usecase)
    reused = await disgise_listener._get_or_create_webhook(rest, 555, disgise, repo, usecase)

    assert created == reused == (1583269721573171200, "test-token")
    rest.create_webhook.assert_awaited_once()


@pytest.mark.asyncio
async def test_edit_uses_webhook_id_and_token_from_stored_url() -> None:
    repo = FakeDisgiseRepository()
    repo.create_webhook(555, "https://discord.com/api/webhooks/123/test-token/")
    repo.register_post(message_id=777, disgise_id=1, user_id=UserId(100))
    event = Mock(author_id=100, channel_id=555)
    event.message.referenced_message = Mock(id=777, webhook_id=123)
    event.message.content = "Correction"
    event.app.rest = AsyncMock()

    with patch.object(disgise_listener, "plugin") as plugin:
        await disgise_listener._maybe_edit_post(event, 555, hikari.UNDEFINED, repo)

    view = plugin.model.component_client.start_view.call_args.args[0]
    assert (view.webhook_id, view.webhook_token) == (123, "test-token")
