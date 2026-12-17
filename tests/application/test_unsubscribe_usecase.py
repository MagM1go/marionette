from collections.abc import Callable

import pytest

from marionette.application.protocols.types import CharacterId
from marionette.application.usecases.unsubscribe_usecase import UnsubscribeUseCase
from marionette.domain.entities.subscription import Subscription
from marionette.domain.exceptions import NotSubscribed
from tests.fakes import FakeSubscriptionRepository, FakeTransaction


@pytest.mark.asyncio
async def test_unsubscribe_removes_subscription(
    subscription_factory: Callable[..., Subscription],
    subscription_repo_factory: Callable[[list[Subscription] | None], FakeSubscriptionRepository],
    fake_transaction: FakeTransaction,
) -> None:
    subscription = subscription_factory(follower_character_id=50, character_author_id=101, character_id=10)
    repo = subscription_repo_factory([subscription])

    await UnsubscribeUseCase(repo, fake_transaction).unsubscribe(CharacterId(50), CharacterId(10))

    assert repo.subscriptions == []
    assert fake_transaction.commit_calls == 1
    assert fake_transaction.rollback_calls == 0


@pytest.mark.asyncio
async def test_unsubscribe_raises_when_not_subscribed(
    subscription_repo_factory: Callable[[list[Subscription] | None], FakeSubscriptionRepository],
    fake_transaction: FakeTransaction,
) -> None:
    repo = subscription_repo_factory([])

    with pytest.raises(NotSubscribed):
        await UnsubscribeUseCase(repo, fake_transaction).unsubscribe(CharacterId(50), CharacterId(10))

    assert fake_transaction.commit_calls == 0
    assert fake_transaction.rollback_calls == 1
