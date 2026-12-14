import sqlite3

import bcrypt
import pytest

from frontend.services import accounts


def test_account_creation_and_sign_in_store_only_a_password_hash(tmp_path, monkeypatch):
    monkeypatch.setattr(accounts, "BCRYPT_ROUNDS", 4)
    db = tmp_path / "accounts.sqlite3"
    password = "a strong local password"

    assert accounts.create_account("Asha", password, path=db) == "Asha"
    assert accounts.authenticate("asha", password, path=db) == "Asha"
    assert accounts.authenticate("asha", "wrong password", path=db) is None

    with sqlite3.connect(db) as connection:
        username, password_hash = connection.execute("SELECT username, password_hash FROM accounts").fetchone()
    assert username == "Asha"
    assert password.encode() not in db.read_bytes()
    assert bcrypt.checkpw(password.encode(), password_hash)

    with pytest.raises(accounts.AccountError, match="already in use"):
        accounts.create_account("ASHA", "another secure password", path=db)


def test_account_validation_and_login_lockout(tmp_path, monkeypatch):
    monkeypatch.setattr(accounts, "BCRYPT_ROUNDS", 4)
    db = tmp_path / "accounts.sqlite3"
    with pytest.raises(accounts.AccountError):
        accounts.create_account("a", "long enough password", path=db)
    with pytest.raises(accounts.AccountError):
        accounts.create_account("valid-user", "short", path=db)
    with pytest.raises(accounts.AccountError):
        accounts.create_account("valid-user", "é" * 40, path=db)

    accounts.create_account("valid-user", "long enough password", path=db)
    for _ in range(accounts.MAX_LOGIN_ATTEMPTS):
        assert accounts.authenticate("valid-user", "not the password", path=db) is None
    with pytest.raises(accounts.LoginLockedError):
        accounts.authenticate("valid-user", "long enough password", path=db)

    with sqlite3.connect(db) as connection:
        connection.execute("UPDATE login_attempts SET locked_until = 0")
    assert accounts.authenticate("valid-user", "long enough password", path=db) == "valid-user"
