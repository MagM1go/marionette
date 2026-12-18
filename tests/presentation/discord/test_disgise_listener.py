from inspect import unwrap
from unittest.mock import AsyncMock, Mock, call, patch

import hikari
import pytest

from marionette.application.protocols import UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.domain.entities.character import CharacterStatus
from marionette.domain.entities.disgise import Disgise
from marionette.domain.exceptions import CharacterNotActive
from marionette.presentation.discord.plugins.disgise import create_plugin, disgise_listener
from marionette.presentation.discord.plugins.disgise.webhook import send_as_disgise
from tests.fakes import FakeDisgiseRepository, FakeTransaction

WEBHOOK_URL = "https://discord.com/api/webhooks/123/test-token"


@pytest.fixture
def mask() -> Disgise:
    return Disgise(id=1, user_id=100, character_name="Airi", ic_trigger="Airi.", message_count=0)


@pytest.fixture
def repo(mask: Disgise) -> FakeDisgiseRepository:
    repo = FakeDisgiseRepository([mask])
    repo.create_webhook(555, WEBHOOK_URL)
    return repo


@pytest.fixture
def event() -> Mock:
    event = Mock(author_id=100, channel_id=555, message_id=666, is_human=True)
    event.message = Mock(content="Airi. Hello", attachments=[], referenced_message=None, message_reference=None)
    event.app.rest = AsyncMock(spec=hikari.api.RESTClient)
    event.app.rest.execute_webhook.return_value = Mock(id=777)
    event.app.rest.create_webhook.return_value = Mock(id=1583269721573171200, token="new-token")
    return event


async def _dispatch(event: Mock, repo: FakeDisgiseRepository, transaction: FakeTransaction) -> Mock:
    with patch.object(disgise_listener, "plugin") as plugin:
        plugin.app.cache.get_thread.return_value = None
        plugin.app.cache.get_guild_channel.return_value = Mock(spec=hikari.GuildTextChannel)
        await unwrap(disgise_listener.disgise_event.metadata.callback)(event, repo, DisgiseUseCase(repo, transaction))
        return plugin


@pytest.mark.parametrize(
    ("content", "expected"),
    [("Airi.", hikari.UNDEFINED), ("Airi.   ", hikari.UNDEFINED), ("Airi. Hello", "Hello")],
)
async def test_post_with_attachments_sends_before_deleting_original(
    fake_transaction: FakeTransaction, event: Mock, repo: FakeDisgiseRepository, mask: Disgise, content: str, expected: str | hikari.UndefinedType
) -> None:
    event.message.content = content
    event.message.attachments = [Mock(spec=hikari.Attachment), Mock(spec=hikari.Attachment)]
    rest = event.app.rest

    await _dispatch(event, repo, fake_transaction)

    assert [entry[0] for entry in rest.mock_calls] == ["execute_webhook", "delete_message"]
    assert rest.execute_webhook.await_args.kwargs["content"] == expected
    assert rest.execute_webhook.await_args.kwargs["attachments"] == event.message.attachments
    rest.delete_message.assert_awaited_once_with(555, 666)
    assert await repo.get_post(777) is not None
    assert mask.message_count == 1
    assert fake_transaction.commit_calls == 1


async def test_attachment_404_keeps_original_and_webhook(fake_transaction: FakeTransaction, event: Mock, repo: FakeDisgiseRepository, mask: Disgise) -> None:
    event.message.attachments = [Mock(spec=hikari.Attachment)]
    event.app.rest.execute_webhook.side_effect = hikari.NotFoundError("https://cdn.example.com/file", {}, b"")

    with pytest.raises(hikari.NotFoundError):
        await _dispatch(event, repo, fake_transaction)

    event.app.rest.delete_message.assert_not_awaited()
    event.app.rest.create_webhook.assert_not_awaited()
    assert not repo.posts
    assert mask.message_count == 0


@pytest.mark.parametrize("content", ["Airi.", "Airi.   ", "Hello", None])
async def test_empty_or_unmatched_message_is_ignored(fake_transaction: FakeTransaction, event: Mock, repo: FakeDisgiseRepository, content: str | None) -> None:
    event.message.content = content
    repo.disgises.append(Disgise(ic_trigger=""))
    await _dispatch(event, repo, fake_transaction)
    assert not event.app.rest.mock_calls


async def test_thread_uses_parent_webhook_longest_trigger_and_fetched_quote(
    fake_transaction: FakeTransaction, event: Mock, repo: FakeDisgiseRepository
) -> None:
    repo.disgises.insert(0, Disgise(ic_trigger="A", user_id=100))
    event.channel_id = 888
    event.message.message_reference = Mock(id=456)
    event.app.rest.fetch_message.return_value = Mock(content="Quoted\n text")
    with patch.object(disgise_listener, "plugin") as plugin:
        plugin.app.cache.get_thread.return_value = Mock(spec=hikari.GuildThreadChannel, parent_id=555)
        await unwrap(disgise_listener.disgise_event.metadata.callback)(event, repo, DisgiseUseCase(repo, fake_transaction))

    sent = event.app.rest.execute_webhook.await_args
    assert sent.args == (123, "test-token")
    assert sent.kwargs["thread"] == 888
    assert sent.kwargs["content"] == "> Quoted text\nHello"
    assert sent.kwargs["attachments"] is hikari.UNDEFINED
    event.app.rest.delete_message.assert_awaited_once_with(888, 666)


async def test_created_and_reused_webhook_return_numeric_id_and_token(fake_transaction: FakeTransaction, event: Mock, mask: Disgise) -> None:
    repo = FakeDisgiseRepository()
    usecase = DisgiseUseCase(repo, fake_transaction)
    rest = event.app.rest
    mask.character_icon_url = "https://example.com/avatar.png"

    for _ in range(2):
        await send_as_disgise(rest, 555, hikari.UNDEFINED, mask, repo, usecase, content="Hello")

    assert [entry.args for entry in rest.execute_webhook.await_args_list] == [(1583269721573171200, "new-token")] * 2
    assert rest.execute_webhook.await_args.kwargs["avatar_url"] == mask.character_icon_url
    rest.create_webhook.assert_awaited_once_with(channel=555, name="Marionette")


async def test_deleted_webhook_replaced_once(fake_transaction: FakeTransaction, event: Mock, repo: FakeDisgiseRepository) -> None:
    rest = event.app.rest
    rest.execute_webhook.side_effect = [hikari.NotFoundError(WEBHOOK_URL, {}, b"", code=10015), Mock(id=777)]
    await _dispatch(event, repo, fake_transaction)
    assert [entry.args for entry in rest.execute_webhook.await_args_list] == [(123, "test-token"), (1583269721573171200, "new-token")]
    assert repo.webhooks[0].url == "https://discord.com/api/webhooks/1583269721573171200/new-token"
    rest.create_webhook.assert_awaited_once()
    rest.delete_message.assert_awaited_once()


async def test_edit_uses_webhook_id_and_token_from_stored_url(event: Mock, repo: FakeDisgiseRepository, fake_transaction: FakeTransaction) -> None:
    repo.webhooks[0].url += "/"
    await repo.register_post(message_id=777, disgise_id=1, user_id=UserId(100))
    event.message.referenced_message = Mock(id=777, webhook_id=123)
    event.message.content = "Correction"
    event.message.attachments = [Mock(filename="new.png", url="https://example.com/image")]
    rest = event.app.rest
    old_file = Mock(spec=hikari.Attachment)
    rest.fetch_webhook_message.return_value = Mock(attachments=[old_file])

    plugin = await _dispatch(event, repo, fake_transaction)
    view = plugin.model.component_client.start_view.call_args.args[0]
    assert (view.webhook_id, view.webhook_token) == (123, "test-token")
    context = AsyncMock()
    context.user.id = 100
    context.message.id = 999
    assert await view.view_check(context)
    await view.confirm.callback(context)

    context.defer.assert_awaited_once()
    kept, uploaded = rest.edit_webhook_message.await_args.kwargs["attachments"]
    assert kept is old_file
    assert isinstance(uploaded, hikari.URL) and uploaded.filename == "new.png"
    assert rest.delete_message.await_args_list == [call(555, 666), call(555, 999)]


@pytest.mark.parametrize(("author", "webhook"), [(200, 123), (100, 321)])
async def test_edit_requires_matching_author_and_webhook(
    event: Mock, repo: FakeDisgiseRepository, fake_transaction: FakeTransaction, author: int, webhook: int
) -> None:
    await repo.register_post(777, 1, UserId(author))
    event.message.referenced_message = Mock(id=777, webhook_id=webhook)
    event.message.content = "Correction"

    await _dispatch(event, repo, fake_transaction)

    event.app.rest.create_message.assert_not_awaited()


async def test_edit_rejects_other_users_and_keeps_correction_on_failure(event: Mock, repo: FakeDisgiseRepository, fake_transaction: FakeTransaction) -> None:
    await repo.register_post(777, 1, UserId(100))
    event.message.referenced_message = Mock(id=777, webhook_id=123)
    event.message.content = "Correction"
    event.app.rest.edit_webhook_message.side_effect = hikari.NotFoundError(WEBHOOK_URL, {}, b"", code=10008)

    plugin = await _dispatch(event, repo, fake_transaction)
    view = plugin.model.component_client.start_view.call_args.args[0]
    context = AsyncMock()
    context.user.id = 200
    context.message.id = 999
    assert not await view.view_check(context)
    context.user.id = 100
    assert await view.view_check(context)
    await view.confirm.callback(context)

    event.app.rest.fetch_webhook_message.assert_not_awaited()
    event.app.rest.delete_message.assert_awaited_once_with(555, 999)


async def test_manual_character_input_cannot_bypass_active_status() -> None:
    command = create_plugin.DisgiseCreateCharacter.metadata.owner
    repo = AsyncMock()
    repo.get_by_user_id_and_name.return_value = Mock(status=CharacterStatus.ABANDONED)
    usecase = AsyncMock()
    with pytest.raises(CharacterNotActive):
        await unwrap(command.callback)(Mock(character_name="Airi"), Mock(), repo, usecase)
    usecase.create.assert_not_awaited()


async def test_long_reply_sends_quote_separately_and_attaches_only_once(event: Mock, repo: FakeDisgiseRepository, fake_transaction: FakeTransaction) -> None:
    event.message.referenced_message = Mock(content="Quote")
    event.message.content = "Airi. " + "x" * 2000
    event.message.attachments = [Mock(spec=hikari.Attachment)]
    event.app.rest.execute_webhook.side_effect = [Mock(id=776), Mock(id=777)]

    await _dispatch(event, repo, fake_transaction)

    quote, body = event.app.rest.execute_webhook.await_args_list
    assert quote.kwargs["content"] == "> Quote"
    assert quote.kwargs["attachments"] is hikari.UNDEFINED
    assert body.kwargs["content"] == "x" * 2000
    assert body.kwargs["attachments"] == event.message.attachments
    assert [post.message_id for post in repo.posts] == [777]


async def test_concurrent_sender_uses_winning_webhook_and_cleans_up_its_own(event: Mock, mask: Disgise, fake_transaction: FakeTransaction) -> None:
    repo = FakeDisgiseRepository([mask])
    rest = event.app.rest

    async def create_while_other_sender_registers(*, channel: int, name: str) -> Mock:
        repo.create_webhook(channel, WEBHOOK_URL)
        return Mock(id=987, token="unused-token")

    rest.create_webhook.side_effect = create_while_other_sender_registers
    await _dispatch(event, repo, fake_transaction)

    rest.delete_webhook.assert_awaited_once_with(987, token="unused-token")
    assert rest.execute_webhook.await_args.args == (123, "test-token")
    assert len(repo.webhooks) == 1
