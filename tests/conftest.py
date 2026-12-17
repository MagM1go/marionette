import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from marionette.application.protocols import UserId
from marionette.domain.entities.staff import Staff, StaffRoles
from marionette.domain.entities.subscription import Subscription
from marionette.domain.permissions.permission import Permission

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from marionette.domain.entities.agency import Agency
from marionette.domain.entities.character import Character, CharacterStatus
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_webhook import DisgiseWebhook
from marionette.domain.entities.vote import Vote, VoteSource
from marionette.domain.roles import Roles
from tests.fakes import (
    FakeAgencyRepository,
    FakeCharacterRepository,
    FakeDisgiseRepository,
    FakeStaffRepository,
    FakeSubscriptionRepository,
    FakeTransaction,
    FakeVoteRepository,
)


@pytest.fixture
def agency_factory() -> Callable[..., Agency]:
    def factory(
        *,
        id: int = 7,
        owner_id: int = 1,
        name: str = "Starlight",
        rating: int = 400,
    ) -> Agency:
        return Agency(
            id=id,
            owner_id=owner_id,
            name=name,
            rating=rating,
        )

    return factory


@pytest.fixture
def character_factory() -> Callable[..., Character]:
    def factory(
        *,
        id: int = 10,
        user_id: int = 100,
        name: str = "Airi",
        reputation: int = 100,
        entered_channel_id: int | None = None,
        agency: Agency | None = None,
        agency_id: int | None = None,
        role: Roles = Roles.IDOL,
        biography: str = "",
        last_exposed_at: datetime | None = None,
        status: CharacterStatus = CharacterStatus.IS_ACTIVE,
    ) -> Character:
        actual_agency = agency
        actual_agency_id = agency_id
        if actual_agency is not None and actual_agency_id is None:
            actual_agency_id = actual_agency.id

        return Character(
            id=id,
            user_id=user_id,
            name=name,
            role=role,
            biography=biography,
            birthday=datetime(2000, 1, 1),
            entered_channel_id=entered_channel_id,
            reputation=reputation,
            agency=actual_agency,
            agency_id=actual_agency_id,
            is_active=False,
            is_in_performance=False,
            last_exposed_at=last_exposed_at,
            status=status,
            image_url=None,
        )

    return factory


@pytest.fixture
def character_repo_factory() -> Callable[[list[Character] | None], FakeCharacterRepository]:
    def factory(
        characters: list[Character] | None = None,
    ) -> FakeCharacterRepository:
        return FakeCharacterRepository(characters or [])

    return factory


@pytest.fixture
def agency_repo_factory() -> Callable[[list[Agency]], FakeAgencyRepository]:
    def factory(agencies: list[Agency]) -> FakeAgencyRepository:
        return FakeAgencyRepository(agencies)

    return factory


@pytest.fixture
def vote_factory() -> Callable[..., Vote]:
    def factory(
        *,
        character_id: int = 100,
        voted_by: int = 101,
        voted_at: datetime | None = None,
        source: VoteSource = VoteSource.COMMAND,
        perfomance_id: int | None = None,
        obtained: bool = False,
    ) -> Vote:
        return Vote(
            character_id=character_id,
            voted_by=voted_by,
            voted_at=voted_at or datetime.now(UTC),
            source=source,
            perfomance_id=perfomance_id,
            obtained=obtained,
        )

    return factory


@pytest.fixture
def vote_repo_factory() -> Callable[[list[Vote] | None], FakeVoteRepository]:
    def factory(votes: list[Vote] | None = None) -> FakeVoteRepository:
        return FakeVoteRepository(votes)

    return factory


@pytest.fixture
def subscription_factory() -> Callable[..., Subscription]:
    def factory(*, follower_character_id: int = 101, character_author_id: int = 102, character_id: int = 100, followed_at: datetime | None = None) -> Subscription:
        return Subscription(follower_character_id=follower_character_id, character_author_id=character_author_id, character_id=character_id, followed_at=followed_at)

    return factory


@pytest.fixture
def subscription_repo_factory() -> Callable[[list[Subscription] | None], FakeSubscriptionRepository]:
    def factory(subscriptions: list[Subscription] | None = None) -> FakeSubscriptionRepository:
        return FakeSubscriptionRepository(subscriptions)

    return factory


@pytest.fixture
def staff_factory() -> Callable[..., Staff]:
    def factory(*, user_id: UserId, role: StaffRoles, permissions: list[Permission]) -> Staff:
        return Staff(user_id=user_id, role=role, permissions=permissions)

    return factory


@pytest.fixture
def staff_repo_factory() -> Callable[[list[Staff] | None], FakeStaffRepository]:
    def factory(staff_list: list[Staff] | None = None) -> FakeStaffRepository:
        return FakeStaffRepository(staff_list)

    return factory


@pytest.fixture
def fake_transaction() -> FakeTransaction:
    return FakeTransaction()


@pytest.fixture
def disgise_repo_factory() -> Callable[[tuple[list[Disgise], list[DisgiseWebhook]] | None], FakeDisgiseRepository]:
    def factory(
        state: tuple[list[Disgise], list[DisgiseWebhook]] | None = None,
    ) -> FakeDisgiseRepository:
        disgises, webhooks = state if state is not None else ([], [])
        return FakeDisgiseRepository(disgises, webhooks)

    return factory
