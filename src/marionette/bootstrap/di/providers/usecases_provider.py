import random
from collections.abc import Callable

from dishka import Provider, Scope, provide

from marionette.application.usecases.character.register_character_usecase import RegisterUseCase
from marionette.application.usecases.delete_offtopic_message_usecase import DeleteOfftopicMessageUseCase
from marionette.application.usecases.demote_usecase import DemoteStaffUseCase
from marionette.application.usecases.disgise_usecase import DisgiseUseCase
from marionette.application.usecases.enter_location_usecase import EnterLocationUseCase
from marionette.application.usecases.exit_usecase import ExitLocationUseCase
from marionette.application.usecases.moderation.approve_character_usecase import ApproveCharacterUseCase
from marionette.application.usecases.moderation.ban_character_usecase import BanCharacterUseCase
from marionette.application.usecases.moderation.decline_character_usecase import DeclineCharacterUseCase
from marionette.application.usecases.moderation.report_usecase import ReportUseCase
from marionette.application.usecases.onboarding.accept_onboarding_rules_usecase import AcceptOnboardingRulesUseCase
from marionette.application.usecases.onboarding.complete_onboarding_usecase import CompleteOnboardingUseCase
from marionette.application.usecases.onboarding.move_onboarding_to_intro_usecase import MoveOnboardingToIntroUseCase
from marionette.application.usecases.onboarding.move_onboarding_to_rules_usecase import MoveOnboardingToRulesUseCase
from marionette.application.usecases.onboarding.reset_onboarding_usecase import OnboardingResetUseCase
from marionette.application.usecases.onboarding.start_onboarding_usecase import StartOnboardingUseCase
from marionette.application.usecases.paparazzi_usecase import PaparazziUseCase
from marionette.application.usecases.perfomance_obtain_usecase import PerfomanceObtainUseCase
from marionette.application.usecases.profile.summary_usecase import ProfileSummaryUseCase
from marionette.application.usecases.promote_usecase import PromoteStaffUseCase
from marionette.application.usecases.season_reset_usecase import ResetSeasonRatingUseCase
from marionette.application.usecases.subscribe_usecase import SubscribeUseCase
from marionette.application.usecases.unsubscribe_usecase import UnsubscribeUseCase
from marionette.application.usecases.vote.perfomance_vote_usecase import PerfomanceVoteUseCase
from marionette.application.usecases.vote.vote_usecase import VoteUseCase
from marionette.domain.services.rating_service import RatingService
from marionette.presentation.discord.ui.onboarding.dispatcher import OnboardingActionDispatcher
from marionette.presentation.discord.ui.onboarding.step_assets import OnboardingStepAssets


class UseCaseProvider(Provider):
    scope = Scope.REQUEST

    def get_roll(self) -> Callable[[int, int], int]:
        return random.randint

    roll = provide(get_roll)
    rating_service = provide(RatingService)

    paparazzi_usecase = provide(PaparazziUseCase)
    start_onboarding_usecase = provide(StartOnboardingUseCase)
    move_onboarding_to_intro_usecase = provide(MoveOnboardingToIntroUseCase)
    move_onboarding_to_rules_usecase = provide(MoveOnboardingToRulesUseCase)
    accept_onboarding_rules_usecase = provide(AcceptOnboardingRulesUseCase)
    complete_onboarding_usecase = provide(CompleteOnboardingUseCase)
    onboarding_reset_usecase = provide(OnboardingResetUseCase)
    onboarding_step_assets = provide(OnboardingStepAssets)
    onboarding_action_dispatcher = provide(OnboardingActionDispatcher)
    entrance_usecase = provide(EnterLocationUseCase)
    exit_usecase = provide(ExitLocationUseCase)
    moderation_usecase = provide(DeleteOfftopicMessageUseCase)
    season_reset_usecase = provide(ResetSeasonRatingUseCase)
    register_usecase = provide(RegisterUseCase)
    vote_usecase = provide(VoteUseCase)
    perfomance_vote_usecase = provide(PerfomanceVoteUseCase)
    approve_usecase = provide(ApproveCharacterUseCase)
    decline_usecase = provide(DeclineCharacterUseCase)
    ban_usecase = provide(BanCharacterUseCase)
    summary_usecase = provide(ProfileSummaryUseCase)
    subscribe_usecase = provide(SubscribeUseCase)
    promote_usecase = provide(PromoteStaffUseCase)
    unsubscribe_usecase = provide(UnsubscribeUseCase)
    demote_usecase = provide(DemoteStaffUseCase)
    report_usecase = provide(ReportUseCase)
    perfomance_obtain_usecase = provide(PerfomanceObtainUseCase)
    disgise_usecase = provide(DisgiseUseCase)
