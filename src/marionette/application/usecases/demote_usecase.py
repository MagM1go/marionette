from marionette.application.protocols import UserId
from marionette.application.protocols.repositories.staff_repository import StaffRepository
from marionette.application.protocols.transaction import Transaction
from marionette.domain.entities.staff import StaffRoles


class DemoteStaffUseCase:
    def __init__(self, repository: StaffRepository, transaction: Transaction) -> None:
        self._repository = repository
        self._transaction = transaction

    async def demote(self, user_id: UserId, role: StaffRoles) -> None:
        async with self._transaction:
            staff = await self._repository.get_by_user_id(user_id=user_id)
            if staff is not None and staff.role == role:
                await self._repository.delete(staff)

            await self._transaction.commit()
