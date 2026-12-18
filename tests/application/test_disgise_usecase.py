from collections.abc import Callable

import pytest

from marionette.application.protocols.types import CharacterId, UserId
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_webhook import DisgiseWebhook
from marionette.domain.exceptions import InvalidDisgiseIcon, InvalidDisgiseName, InvalidDisgiseTrigger
from tests.fakes import FakeDisgiseRepository, FakeTransaction


def _disgise(
    disgise_id: int = 1,
    user_id: int = 100,
    character_id: int | None = 10,
    ic_trigger: str = "Airi.",
    character_name: str = "Airi",
    message_count: int = 0,
) -> Disgise:
    return Disgise(
        id=disgise_id,
        user_id=user_id,
        character_id=character_id,
        ic_trigger=ic_trigger,
        character_name=character_name,
        character_icon_url=None,
        message_count=message_count,
    )


@pytest.mark.asyncio
async def test_create_stores_character_disgise(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    repo = disgise_repo_factory(None)

    await DisgiseUseCase(repo, fake_transaction).create(UserId(100), CharacterId(10), "Airi.", "Airi", None)

    assert len(repo.disgises) == 1
    assert repo.disgises[0].user_id == 100
    assert repo.disgises[0].character_id == 10
    assert repo.disgises[0].ic_trigger == "Airi."
    assert repo.disgises[0].character_name == "Airi"
    assert repo.disgises[0].message_count == 0
    assert fake_transaction.commit_calls == 1
    assert fake_transaction.rollback_calls == 0


@pytest.mark.asyncio
async def test_create_stores_custom_disgise_without_character(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    repo = disgise_repo_factory(None)

    await DisgiseUseCase(repo, fake_transaction).create(UserId(100), None, "кукла.", "Марионетка", "https://example.com/icon.png")

    assert len(repo.disgises) == 1
    assert repo.disgises[0].character_id is None
    assert repo.disgises[0].user_id == 100
    assert repo.disgises[0].character_name == "Марионетка"
    assert repo.disgises[0].character_icon_url == "https://example.com/icon.png"


@pytest.mark.asyncio
async def test_create_updates_existing_disgise_with_same_trigger(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    existing = _disgise(ic_trigger="Airi.", character_name="Airi", message_count=7)
    repo = disgise_repo_factory(([existing], []))

    await DisgiseUseCase(repo, fake_transaction).create(UserId(100), None, "Airi.", "Марионетка", None)

    assert len(repo.disgises) == 1
    assert repo.disgises[0].character_id is None
    assert repo.disgises[0].character_name == "Марионетка"
    assert repo.disgises[0].message_count == 7


@pytest.mark.asyncio
async def test_count_message_increments_counter(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    existing = _disgise(message_count=3)
    repo = disgise_repo_factory(([existing], []))

    await DisgiseUseCase(repo, fake_transaction).count_message(existing.id)

    assert repo.disgises[0].message_count == 4
    assert fake_transaction.commit_calls == 1


@pytest.mark.asyncio
async def test_count_message_ignores_unknown_disgise(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    repo = disgise_repo_factory(None)

    await DisgiseUseCase(repo, fake_transaction).count_message(999)

    assert repo.disgises == []
    assert fake_transaction.commit_calls == 1


@pytest.mark.asyncio
async def test_register_webhook_is_idempotent_per_channel(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    repo = disgise_repo_factory(None)
    usecase = DisgiseUseCase(repo, fake_transaction)
    url = "https://discord.com/api/webhooks/1/abc"

    await usecase.register_webhook(555, url)
    await usecase.register_webhook(555, "https://discord.com/api/webhooks/1/other")

    assert len(repo.webhooks) == 1
    assert repo.webhooks[0].channel_id == 555
    assert repo.webhooks[0].url == url


@pytest.mark.asyncio
async def test_register_post_stores_webhook_message(
    disgise_repo_factory: Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository],
    fake_transaction: FakeTransaction,
) -> None:
    mask = _disgise()
    repo = disgise_repo_factory(([mask], []))

    await DisgiseUseCase(repo, fake_transaction).register_post(777, 1, UserId(100))
    await DisgiseUseCase(repo, fake_transaction).register_post(777, 1, UserId(100))

    assert mask.message_count == 1
    assert len(repo.posts) == 1
    assert repo.posts[0].message_id == 777
    assert repo.posts[0].disgise_id == 1
    assert repo.posts[0].user_id == 100
    assert fake_transaction.commit_calls == 2


@pytest.mark.parametrize(
    ("trigger", "name", "icon", "error"),
    [
        ("  ", "Airi", None, InvalidDisgiseTrigger),
        ("x" * 256, "Airi", None, InvalidDisgiseTrigger),
        ("A.", " ", None, InvalidDisgiseName),
        ("A.", "Airi", "file:///avatar.png", InvalidDisgiseIcon),
        ("A.", "Airi", "https://[", InvalidDisgiseIcon),
    ],
)
async def test_invalid_mask_is_not_saved(fake_transaction: FakeTransaction, trigger: str, name: str, icon: str | None, error: type[Exception]) -> None:
    repo = FakeDisgiseRepository()
    with pytest.raises(error):
        await DisgiseUseCase(repo, fake_transaction).create(UserId(100), None, trigger, name, icon)
    assert not repo.disgises
    assert fake_transaction.commit_calls == 0


async def test_trigger_is_trimmed_before_updating_mask(fake_transaction: FakeTransaction) -> None:
    repo = FakeDisgiseRepository([_disgise(message_count=5)])
    await DisgiseUseCase(repo, fake_transaction).create(UserId(100), None, "  Airi. ", " New name ", None)
    assert len(repo.disgises) == 1
    assert repo.disgises[0].character_name == "New name"
    assert repo.disgises[0].message_count == 5


async def test_stale_replacement_cannot_overwrite_new_webhook(fake_transaction: FakeTransaction) -> None:
    repo = FakeDisgiseRepository()
    usecase = DisgiseUseCase(repo, fake_transaction)
    await usecase.register_webhook(555, "old")
    assert await usecase.register_webhook(555, "first", replace_url="old") == "first"
    assert await usecase.register_webhook(555, "second", replace_url="old") == "first"
    assert repo.webhooks[0].url == "first"
