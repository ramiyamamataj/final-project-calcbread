import pytest
from pydantic import ValidationError
from app.models.calculation import Calculation
from app.schemas.calculation import CalculationCreate
from app.schemas.user import UserCreate, PasswordChangeRequest
from app.security import hash_password, verify_password, create_access_token


@pytest.mark.parametrize(
    "op,inputs,expected",
    [
        ("add", [10, 5], 15.0),
        ("Add", [10, 5], 15.0),
        ("sub", [20, 7], 13.0),
        ("multiply", [6, 7], 42.0),
        ("divide", [100, 4], 25.0),
        ("power", [2, 5], 32.0),
        ("modulus", [17, 5], 2.0),
    ],
)
def test_calculation_factory_operations(op, inputs, expected):
    calc = Calculation.create(op, inputs, user_id="user-123")
    assert calc.result == expected


def test_calculation_factory_zero_and_unknown_errors():
    with pytest.raises(ValueError, match="Division by zero"):
        Calculation.create("divide", [10, 0], user_id="user-123")
    with pytest.raises(ValueError, match="Modulus by zero"):
        Calculation.create("modulus", [10, 0], user_id="user-123")
    with pytest.raises(ValueError, match="Unsupported calculation type"):
        Calculation.create("logarithm", [10, 2], user_id="user-123")


def test_schemas_and_password_security():
    with pytest.raises(ValidationError):
        CalculationCreate(type="divide", inputs=[10, 0])

    with pytest.raises(ValidationError):
        UserCreate(username="ab", email="bad@example.com", password="short")

    with pytest.raises(ValidationError):
        PasswordChangeRequest(
            current_password="OldPassword1234",
            new_password="NewPassword1234",
            confirm_password="MismatchPassword1234",
        )

    hashed = hash_password("StrongPassword2026!")
    assert hashed != "StrongPassword2026!"
    assert verify_password("StrongPassword2026!", hashed) is True
    assert verify_password("WrongPassword2026!", hashed) is False
    token = create_access_token({"sub": "user-123"})
    assert isinstance(token, str) and len(token) > 20
