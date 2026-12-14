"""Local prototype accounts backed by SQLite and bcrypt password hashes."""

from __future__ import annotations

import os
import sqlite3
import time
import unicodedata
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import bcrypt


MAX_LOGIN_ATTEMPTS = 5
LOCK_SECONDS = 60
BCRYPT_ROUNDS = 12


class AccountError(ValueError):
    """An account could not be created with the supplied details."""


class LoginLockedError(AccountError):
    """Too many unsuccessful sign-in attempts were made recently."""


class AccountStorageError(RuntimeError):
    """The configured account store could not be reached or updated."""


def _postgres_driver():
    try:
        import psycopg
    except ImportError as exc:
        raise AccountStorageError("PostgreSQL support is not installed.") from exc
    return psycopg


def _initialize_postgres(connection) -> None:
    # Serialize initial DDL across cold starts. Finish this transaction before
    # password verification so unrelated sign-ins do not hold a global lock.
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", (730219775,))
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS nyayasetu_accounts (
                username_key TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                password_hash BYTEA NOT NULL
            )"""
        )
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS nyayasetu_login_attempts (
                username_key TEXT PRIMARY KEY,
                failures INTEGER NOT NULL,
                locked_until DOUBLE PRECISION NOT NULL
            )"""
        )


def _create_postgres_account(database_url: str, username_key: str, display: str, password_hash: bytes) -> str:
    psycopg = _postgres_driver()
    try:
        with psycopg.connect(database_url, connect_timeout=10) as connection:
            _initialize_postgres(connection)
            with connection.transaction(), connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO nyayasetu_accounts (username_key, username, password_hash) VALUES (%s, %s, %s)",
                    (username_key, display, password_hash),
                )
    except psycopg.errors.UniqueViolation as exc:
        raise AccountError("That username is already in use.") from exc
    except psycopg.Error as exc:
        raise AccountStorageError("The account database could not be opened.") from exc
    return display


def _authenticate_postgres(database_url: str, username_key: str, candidate: bytes, valid_length: bool) -> str | None:
    psycopg = _postgres_driver()
    try:
        with psycopg.connect(database_url, connect_timeout=10) as connection:
            _initialize_postgres(connection)
            with connection.transaction(), connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO nyayasetu_login_attempts (username_key, failures, locked_until)
                       VALUES (%s, 0, 0) ON CONFLICT (username_key) DO NOTHING""",
                    (username_key,),
                )
                cursor.execute(
                    "SELECT failures, locked_until FROM nyayasetu_login_attempts WHERE username_key = %s FOR UPDATE",
                    (username_key,),
                )
                failures, locked_until = cursor.fetchone()
                now = time.time()
                if locked_until > now:
                    raise LoginLockedError("Too many attempts. Please wait a minute and try again.")
                cursor.execute(
                    "SELECT username, password_hash FROM nyayasetu_accounts WHERE username_key = %s",
                    (username_key,),
                )
                account = cursor.fetchone()
                password_hash = bytes(account[1]) if account else _dummy_password_hash()
                matches = bcrypt.checkpw(candidate, password_hash) and valid_length
                if account and matches:
                    cursor.execute("DELETE FROM nyayasetu_login_attempts WHERE username_key = %s", (username_key,))
                    return account[0]
                failures = (failures if not locked_until else 0) + 1
                locked_until = now + LOCK_SECONDS if failures >= MAX_LOGIN_ATTEMPTS else 0
                cursor.execute(
                    "UPDATE nyayasetu_login_attempts SET failures = %s, locked_until = %s WHERE username_key = %s",
                    (failures, locked_until, username_key),
                )
                return None
    except psycopg.Error as exc:
        raise AccountStorageError("The account database could not be opened.") from exc


def account_database_path() -> Path:
    configured = os.getenv("NYAYASETU_ACCOUNTS_DB")
    if configured:
        return Path(configured)
    return Path(__file__).resolve().parents[2] / "data" / "processed" / "accounts.sqlite3"


def _connect(path: Path | None = None) -> sqlite3.Connection:
    db_path = path or account_database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS accounts (
            username_key TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            password_hash BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS login_attempts (
            username_key TEXT PRIMARY KEY,
            failures INTEGER NOT NULL,
            locked_until REAL NOT NULL
        );
        """
    )
    return connection


def _username_parts(username: str) -> tuple[str, str]:
    display = unicodedata.normalize("NFKC", username).strip()
    if not 3 <= len(display) <= 64 or not all(
        char.isalnum() or char in "._-@" for char in display
    ):
        raise AccountError("Use 3–64 letters, numbers, or . _ - @ for your username.")
    return display.casefold(), display


def _password_bytes(password: str, *, validate_length: bool) -> bytes:
    encoded = password.encode("utf-8")
    if validate_length and (len(password) < 10 or len(encoded) > 72):
        raise AccountError("Use at least 10 characters and no more than 72 UTF-8 bytes for your password.")
    return encoded


@lru_cache(maxsize=1)
def _dummy_password_hash() -> bytes:
    # Make a missing-account check perform the same kind of password work.
    return bcrypt.hashpw(b"not a real account password", bcrypt.gensalt(rounds=BCRYPT_ROUNDS))


def create_account(username: str, password: str, *, path: Path | None = None) -> str:
    username_key, display = _username_parts(username)
    password_hash = bcrypt.hashpw(
        _password_bytes(password, validate_length=True), bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    )
    database_url = os.getenv("NYAYASETU_ACCOUNTS_DATABASE_URL") if path is None else None
    if database_url:
        return _create_postgres_account(database_url, username_key, display, password_hash)
    try:
        with closing(_connect(path)) as connection, connection:
            connection.execute(
                "INSERT INTO accounts (username_key, username, password_hash) VALUES (?, ?, ?)",
                (username_key, display, password_hash),
            )
    except sqlite3.IntegrityError as exc:
        raise AccountError("That username is already in use on this computer.") from exc
    return display


def authenticate(username: str, password: str, *, path: Path | None = None) -> str | None:
    try:
        username_key, _ = _username_parts(username)
    except AccountError:
        # This value cannot pass username validation and is valid PostgreSQL text.
        username_key = "!invalid-username"

    password_bytes = _password_bytes(password, validate_length=False)
    candidate = password_bytes if len(password_bytes) <= 72 else b""
    database_url = os.getenv("NYAYASETU_ACCOUNTS_DATABASE_URL") if path is None else None
    if database_url:
        return _authenticate_postgres(database_url, username_key, candidate, len(password_bytes) <= 72)
    now = time.time()

    with closing(_connect(path)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        attempt = connection.execute(
            "SELECT failures, locked_until FROM login_attempts WHERE username_key = ?",
            (username_key,),
        ).fetchone()
        if attempt and attempt["locked_until"] > now:
            raise LoginLockedError("Too many attempts. Please wait a minute and try again.")

        account = connection.execute(
            "SELECT username, password_hash FROM accounts WHERE username_key = ?", (username_key,)
        ).fetchone()
        password_hash = account["password_hash"] if account else _dummy_password_hash()
        matches = bcrypt.checkpw(candidate, password_hash) and len(password_bytes) <= 72
        if account and matches:
            connection.execute("DELETE FROM login_attempts WHERE username_key = ?", (username_key,))
            return account["username"]

        failures = (attempt["failures"] if attempt and not attempt["locked_until"] else 0) + 1
        locked_until = now + LOCK_SECONDS if failures >= MAX_LOGIN_ATTEMPTS else 0
        connection.execute(
            """INSERT INTO login_attempts (username_key, failures, locked_until) VALUES (?, ?, ?)
               ON CONFLICT(username_key) DO UPDATE SET
                   failures = excluded.failures, locked_until = excluded.locked_until""",
            (username_key, failures, locked_until),
        )
        return None
