from collections.abc import Callable

import pytest

from marionette.application.protocols.types import UserId
from marionette.application.usecases.demote_usecase import DemoteStaffUseCase
from marionette.domain.entities.staff import Staff, StaffRoles
from marionette.domain.permissions.ignore_entrance import IgnoreEntrancePermission
from tests.fakes import FakeStaffRepository, FakeTransaction


@pytest.mark.asyncio
async def test_demote_removes_matching_staff_record(
    staff_factory: Callable[..., Staff],
    staff_repo_factory: Callable[[list[Staff] | None], FakeStaffRepository],
    fake_transaction: FakeTransaction,
) -> None:
    staff = staff_factory(user_id=UserId(100), role=StaffRoles.GAME_MASTER, permissions=[IgnoreEntrancePermission])
    repo = staff_repo_factory([staff])

    await DemoteStaffUseCase(repo, fake_transaction).demote(UserId(100), StaffRoles.GAME_MASTER)

    assert repo._staff == []
    assert fake_transaction.commit_calls == 1
    assert fake_transaction.rollback_calls == 0


@pytest.mark.asyncio
async def test_demote_keeps_staff_with_other_role(
    staff_factory: Callable[..., Staff],
    staff_repo_factory: Callable[[list[Staff] | None], FakeStaffRepository],
    fake_transaction: FakeTransaction,
) -> None:
    staff = staff_factory(user_id=UserId(100), role=StaffRoles.ALL_MIGHT, permissions=[IgnoreEntrancePermission])
    repo = staff_repo_factory([staff])

    await DemoteStaffUseCase(repo, fake_transaction).demote(UserId(100), StaffRoles.GAME_MASTER)

    assert repo._staff == [staff]
    assert fake_transaction.commit_calls == 1
