import pytest
from app.contexts.users.domain.user import User, InvalidEmailError, InvalidNameError

def test_user_valid():
    u = User(id=None, name="Alice", email="alice@example.com", password_hash="hash")
    assert u.name == "Alice"
    assert u.email == "alice@example.com"

def test_user_invalid_email():
    with pytest.raises(InvalidEmailError):
        User(id=None, name="Bob", email="bad-email", password_hash="hash")

def test_user_invalid_name():
    with pytest.raises(InvalidNameError):
        User(id=None, name="   ", email="bob@example.com", password_hash="hash")
