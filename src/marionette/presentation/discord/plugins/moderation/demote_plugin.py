import crescent
import hikari

from marionette.application.protocols import UserId
from marionette.application.usecases.demote_usecase import DemoteStaffUseCase
from marionette.bootstrap.di.container import CrescentContainer
from marionette.bootstrap.di.inject import Inject, inject
from marionette.domain.entities.staff import StaffRoles
from marionette.presentation.discord.presenters.demote_presenter import DemotePresenter

plugin = crescent.Plugin[hikari.GatewayBot, CrescentContainer]()


@plugin.include
@crescent.command(name="demote", description="Забрать стафф-роль у участника", default_member_permissions=hikari.Permissions.ADMINISTRATOR)
class DemoteCommand:
    user = crescent.option(hikari.User, "пользователь")
    role = crescent.option(str, "забираемая роль", choices=[(role.name, role.name) for role in StaffRoles])

    @inject(lambda: plugin.model.dishka())
    async def callback(self, ctx: crescent.Context, usecase: Inject[DemoteStaffUseCase]) -> None:
        await usecase.demote(user_id=UserId(self.user.id), role=StaffRoles[self.role])
        await ctx.respond(DemotePresenter.present(self.user.mention, self.role))
