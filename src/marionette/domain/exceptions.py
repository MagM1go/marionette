from datetime import timedelta


class DomainException(Exception): ...


class InvalidDisgiseTrigger(DomainException): ...


class InvalidDisgiseName(DomainException): ...


class InvalidDisgiseIcon(DomainException): ...


class CharacterNotFound(DomainException):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name


class AlreadyInLocation(DomainException):
    def __init__(self, channel_id: int) -> None:
        super().__init__()
        self.channel_id = channel_id


class AnotherCharacterIsActive(DomainException):
    def __init__(self, character_name: str) -> None:
        super().__init__()
        self.character_name = character_name


class WrongChannel(DomainException):
    def __init__(self, expected_channel_id: int) -> None:
        super().__init__()
        self.expected_channel_id = expected_channel_id


class CharacterWithoutAgencyError(DomainException): ...


class CharacterNotInLocation(DomainException): ...


class CharacterIsTooYoung(DomainException): ...


class CharacterIsViewer(DomainException): ...


class CharacterNotActive(DomainException):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name


class CharacterIsEqual(DomainException): ...


class TooManyCharacters(DomainException): ...


class CharacterIsAbandoned(DomainException): ...


class CharacterAlreadyActive(DomainException): ...


class OnboardingTransitionError(DomainException): ...


class OnboardingNotFoundError(DomainException): ...


class OnboardingRulesAlreadyAcceptedError(DomainException): ...


class CharacterBirthdayIncorrect(DomainException): ...


class CharacterSmallBiography(DomainException): ...


class VoteOnCooldown(DomainException):
    def __init__(self, character_name: str, remaining_time: timedelta) -> None:
        super().__init__()
        self.character_name = character_name
        self.remaining_time = remaining_time


class VoterOnCooldown(DomainException):
    def __init__(self, remaining_time: timedelta) -> None:
        super().__init__()
        self.remaining_time = remaining_time


class HasNoCharacters(DomainException): ...


class OwnerHasNoCharacters(DomainException): ...


class CanNotVoteYourself(DomainException): ...


class AlreadyVotedForPerfomance(DomainException): ...


class CanNotSubscribeYourself(DomainException): ...


class AlreadySubscribed(DomainException): ...


class NotSubscribed(DomainException): ...
