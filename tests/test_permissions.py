
import pytest
from fastapi import HTTPException

from app.services.permissions import require_roles


class FakeUser:
    def __init__(self, role):
        self.role = role


def test_admin_role_is_allowed():
    checker = require_roles("Administrator")

    result = checker(current_user=FakeUser("Administrator"))

    assert result.role == "Administrator"


def test_employee_cannot_access_admin_route():
    checker = require_roles("Administrator")

    with pytest.raises(HTTPException) as error:
        checker(current_user=FakeUser("Employee"))

    assert error.value.status_code == 403


def test_support_agent_cannot_access_admin_route():
    checker = require_roles("Administrator")

    with pytest.raises(HTTPException) as error:
        checker(current_user=FakeUser("Support Agent"))

    assert error.value.status_code == 403
