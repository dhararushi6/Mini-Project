"""Account storage integration test; uses only an explicitly supplied test database."""

import os
from uuid import uuid4

import bcrypt
import pytest

from frontend.services import accounts


def test_postgres_accounts_survive_connections_and_enforce_lockout(monkeypatch):
    url = os.getenv("NYAYASETU_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set NYAYASETU_TEST_DATABASE_URL to an isolated PostgreSQL test database.")
    psycopg = pytest.importorskip("psycopg")
    monkeypatch.setenv("NYAYASETU_ACCOUNTS_DATABASE_URL", url)
    monkeypatch.setattr(accounts, "BCRYPT_ROUNDS", 4)
    username = f"test_{uuid4().hex}"
    password = "test password for this account"

    try:
        assert accounts.create_account(username, password) == username
        assert accounts.authenticate(username.upper(), password) == username
        with pytest.raises(accounts.AccountError, match="already in use"):
            accounts.create_account(username.upper(), password)

        with psycopg.connect(url) as connection:
            row = connection.execute(
                "SELECT password_hash FROM nyayasetu_accounts WHERE username_key = %s", (username,)
            ).fetchone()
        assert bytes(row[0]) != password.encode()
        assert bcrypt.checkpw(password.encode(), bytes(row[0]))

        for _ in range(accounts.MAX_LOGIN_ATTEMPTS):
            assert accounts.authenticate(username, "incorrect password") is None
        with pytest.raises(accounts.LoginLockedError):
            accounts.authenticate(username, password)

        with psycopg.connect(url) as connection:
            connection.execute(
                "UPDATE nyayasetu_login_attempts SET locked_until = 0 WHERE username_key = %s", (username,)
            )
        assert accounts.authenticate(username, password) == username
        assert accounts.authenticate("!invalid-username", password) is None
    finally:
        with psycopg.connect(url) as connection:
            connection.execute("DELETE FROM nyayasetu_accounts WHERE username_key = %s", (username,))
            connection.execute(
                "DELETE FROM nyayasetu_login_attempts WHERE username_key IN (%s, %s)",
                (username, "!invalid-username"),
            )
