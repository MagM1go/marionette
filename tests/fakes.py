from collections.abc import Sequence
from datetime import UTC, date, datetime
from types import TracebackType
from typing import Self

from marionette.application.protocols.types import AgencyId, CharacterId, UserId
from marionette.domain.entities.agency import Agency
from marionette.domain.entities.character import Character, CharacterGender, CharacterStatus
from marionette.domain.entities.disgise import Disgise
from marionette.domain.entities.disgise_post import DisgisePost
from marionette.domain.entities.disgise_webhook import DisgiseWebhook
from marionette.domain.entities.onboarding import OnboardingEvent, OnboardingState, OnboardingStep
from marionette.domain.entities.staff import Staff, StaffRoles
from marionette.domain.entities.subscription import Subscription
from marionette.domain.entities.vote import Vote, VoteSource
from marionette.domain.permissions.permission import Permission
from marionette.domain.roles import Roles


class FakeCharacterRepository:
    def __init__(self, characters: list[Character] | None = None) -> None:
        self.characters = characters or []

    def create(
        self,
        user_id: UserId,
        name: str,
        role: Roles,
        birthday: date | datetime,
        biography: str = "",
        gender: CharacterGender = CharacterGender.FEMALE,
        image_url: str | None = None,
    ) -> Character:
        birthday_datetime = birthday if isinstance(birthday, datetime) else datetime.combine(birthday, datetime.min.time())
        character = Character(
            id=len(self.characters) + 1,
            user_id=user_id,
            name=name,
            role=role,
            biography=biography,
            birthday=birthday_datetime,
            reputation=0,
            is_active=False,
            is_in_performance=False,
            last_exposed_at=None,
            status=CharacterStatus.MODERATION,
            gender=gender,
            image_url="",
        )
        self.characters.append(character)
        return character

    async def get_all(self) -> Sequence[Character]:
        return self.characters

    async def set_active(self, user_id: UserId, name: str, is_active: bool) -> None:
        for character in self.characters:
            if character.user_id == user_id and character.name == name:
                character.is_active = is_active
                return

    async def get_by_user_id_and_name(self, user_id: UserId, name: str) -> Character | None:
        for character in self.characters:
            if character.user_id == user_id and character.name == name:
                return character
        return None

    async def get_all_characters_by_user_id(self, user_id: UserId) -> Sequence[Character]:
        return [character for character in self.characters if character.user_id == user_id]

    async def get_active_characters_by_user_id(self, user_id: UserId) -> Sequence[Character]:
        return [character for character in self.characters if character.user_id == user_id and character.status == CharacterStatus.IS_ACTIVE]

    async def get_by_character_id(self, character_id: CharacterId) -> Character | None:
        for character in self.characters:
            if character.id == character_id:
                return character
        return None

    async def get_entered_character_by_user_id(self, user_id: UserId) -> Character | None:
        for character in self.characters:
            if character.user_id == user_id and character.entered_channel_id is not None:
                return character
        return None

    async def delete(self, character: Character) -> None:
        self.characters.remove(character)


class FakeAgencyRepository:
    def __init__(self, agencies: list[Agency] | None = None) -> None:
        self.agencies = agencies or []

    def create(self, owner_id: UserId, name: str) -> Agency:
        agency = Agency(
            id=len(self.agencies) + 1,
            owner_id=owner_id,
            name=name,
            rating=0,
        )
        self.agencies.append(agency)
        return agency

    async def get_all(self) -> Sequence[Agency]:
        return self.agencies

    async def get_agency_by_id(self, agency_id: AgencyId) -> Agency | None:
        for agency in self.agencies:
            if agency.id == agency_id:
                return agency
        return None


class FakeTransaction:
    def __init__(self) -> None:
        self.commit_calls = 0
        self.rollback_calls = 0

    async def commit(self) -> None:
        self.commit_calls += 1

    async def rollback(self) -> None:
        self.rollback_calls += 1

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None = None,
        exc: BaseException | None = None,
        exc_traceback: TracebackType | None = None,
    ) -> None:
        if exc_type is not None:
            await self.rollback()


class FakeOnboardingRepository:
    def __init__(self, state: OnboardingState | None) -> None:
        self.state = state
        self.logged_events: list[OnboardingEvent] = []

    async def create(self, user_id: UserId, created_at: datetime) -> OnboardingState:
        if self.state is None:
            self.state = OnboardingState(
                user_id=user_id,
                current_step=OnboardingStep.NEWBIE,
                is_complete=False,
                created_at=created_at,
                updated_at=created_at,
            )

        return self.state

    async def reset(self, user_id: UserId, updated_at: datetime) -> OnboardingState:
        if self.state is None:
            self.state = OnboardingState(
                user_id=user_id,
                current_step=OnboardingStep.NEWBIE,
                is_complete=False,
                updated_at=updated_at,
            )

        return self.state

    async def get_by_user_id(self, user_id: UserId) -> OnboardingState | None:
        return self.state

    async def log_event(self, event: OnboardingEvent) -> None:
        self.logged_events.append(event)


class FakeVoteRepository:
    def __init__(self, votes: list[Vote] | None = None) -> None:
        self.votes = votes or []
        self.characters: list[Character] = []

    def create(
        self,
        character_id: CharacterId,
        vote_time: datetime,
        voted_by: UserId,
        reputation: int = 1,
        source: VoteSource = VoteSource.COMMAND,
        perfomance_id: int | None = None,
        obtained: bool = False,
    ) -> Vote:
        vote = Vote(
            character_id=character_id,
            voted_at=vote_time,
            voted_by=voted_by,
            reputation=reputation,
            source=source,
            perfomance_id=perfomance_id,
            obtained=obtained,
        )
        self.votes.append(vote)
        return vote

    async def get_last_command_vote_by_character(self, character_id: CharacterId) -> Vote | None:
        return max(
            (vote for vote in self.votes if vote.character_id == character_id and vote.source == VoteSource.COMMAND),
            key=lambda vote: vote.voted_at,
            default=None,
        )

    async def get_last_command_vote_by_voter(self, voted_by: UserId) -> Vote | None:
        return max(
            (vote for vote in self.votes if vote.voted_by == voted_by and vote.source == VoteSource.COMMAND),
            key=lambda vote: vote.voted_at,
            default=None,
        )

    async def get_vote_by_voter_and_perfomance_id(self, voted_by: UserId, perfomance_id: int) -> Vote | None:
        return next((vote for vote in self.votes if vote.voted_by == voted_by and vote.perfomance_id == perfomance_id), None)

    async def get_not_obtained_perfomance_votes(self) -> Sequence[tuple[Character, Vote]]:
        return [
            (character, vote) for character, vote in zip(self.characters, self.votes, strict=True) if character.id == vote.character_id and not vote.obtained
        ]


class FakeSubscriptionRepository:
    def __init__(self, subscriptions: list[Subscription] | None = None) -> None:
        self.subscriptions = subscriptions or []

    def subscribe(self, follower_character_id: CharacterId, character_author_id: UserId, character_id: CharacterId) -> Subscription:
        subscription = Subscription(
            follower_character_id=follower_character_id,
            character_author_id=character_author_id,
            character_id=character_id,
            followed_at=datetime.now(UTC),
        )
        self.subscriptions.append(subscription)
        return subscription

    async def unsubscribe(self, subscription: Subscription) -> None:
        self.subscriptions.remove(subscription)

    async def get_subscription(self, follower_character_id: CharacterId, character_id: CharacterId) -> Subscription | None:
        return next(
            (sub for sub in self.subscriptions if sub.follower_character_id == follower_character_id and sub.character_id == character_id),
            None,
        )

    async def get_subscriptions_by_follower_characters(self, character_ids: Sequence[CharacterId]) -> Sequence[Subscription]:
        return [sub for sub in self.subscriptions if sub.follower_character_id in character_ids]


class FakeDisgiseRepository:
    def __init__(self, disgises: list[Disgise] | None = None, webhooks: list[DisgiseWebhook] | None = None, posts: list[DisgisePost] | None = None) -> None:
        self.disgises = disgises or []
        self.webhooks = webhooks or []
        self.posts = posts or []

    async def upsert(
        self,
        user_id: UserId,
        character_id: CharacterId | None,
        ic_trigger: str,
        character_name: str,
        character_icon_url: str | None,
    ) -> None:
        disgise = next((d for d in self.disgises if d.user_id == user_id and d.ic_trigger == ic_trigger), None)
        if disgise is None:
            disgise = Disgise(id=len(self.disgises) + 1, user_id=user_id, ic_trigger=ic_trigger, message_count=0)
            self.disgises.append(disgise)
        disgise.character_id = character_id
        disgise.character_name = character_name
        disgise.character_icon_url = character_icon_url

    async def increment_message_count(self, disgise_id: int) -> None:
        for disgise in self.disgises:
            if disgise.id == disgise_id:
                disgise.message_count += 1

    async def get_disgises_by_user_id(self, user_id: UserId) -> Sequence[Disgise]:
        return [disgise for disgise in self.disgises if disgise.user_id == user_id]

    async def save_webhook(self, channel_id: int, url: str, replace_url: str | None) -> str:
        current = await self.get_webhook_by_channel_id(channel_id)
        if current is None:
            return self.create_webhook(channel_id, url).url
        if current.url == replace_url:
            current.url = url
        return current.url

    def create_webhook(self, channel_id: int, url: str) -> DisgiseWebhook:
        webhook = DisgiseWebhook(channel_id=channel_id, url=url)
        self.webhooks.append(webhook)
        return webhook

    async def get_webhook_by_channel_id(self, channel_id: int) -> DisgiseWebhook | None:
        return next((webhook for webhook in self.webhooks if webhook.channel_id == channel_id), None)

    async def register_post(self, message_id: int, disgise_id: int, user_id: UserId) -> bool:
        if await self.get_post(message_id) is not None:
            return False
        post = DisgisePost(message_id=message_id, disgise_id=disgise_id, user_id=user_id)
        self.posts.append(post)
        return True

    async def get_post(self, message_id: int) -> DisgisePost | None:
        return next((post for post in self.posts if post.message_id == message_id), None)


class FakeStaffRepository:
    def __init__(self, staff_list: list[Staff] | None = None) -> None:
        self._staff = staff_list or []

    def create(self, user_id: UserId, role: StaffRoles, permissions: Sequence[Permission]) -> Staff | None:
        s = Staff(user_id=user_id, role=role, permissions=[i.code() for i in permissions])
        self._staff.append(s)
        return s

    async def get_by_user_id(self, user_id: UserId) -> Staff | None:
        return next((i for i in self._staff if i.user_id == user_id), None)

    async def delete(self, staff: Staff) -> None:
        self._staff.remove(staff)
