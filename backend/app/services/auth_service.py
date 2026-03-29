from __future__ import annotations

from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user import get_user_by_email

_password_context = CryptContext(schemes=["argon2"], deprecated="auto")


def is_valid_email(email: str) -> bool:
    return "@" in email and "." in email


def hash_password(password: str) -> str:
    return _password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_context.verify(password, password_hash)


async def register_user(session: AsyncSession, *, email: str, password: str) -> User:
    user = User(email=email.lower().strip(), password_hash=hash_password(password))
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate_user(session: AsyncSession, *, email: str, password: str) -> User | None:
    user = await get_user_by_email(session, email=email)
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
