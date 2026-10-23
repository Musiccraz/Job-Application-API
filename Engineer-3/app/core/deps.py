from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.security import TokenError, decode_access_token
from app.db.session import AsyncSessionLocal, get_db
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

DbSession = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: DbSession
) -> User:
    unauthorized = {"WWW-Authenticate": "Bearer"}
    try:
        user_id = decode_access_token(token)
    except TokenError as exc:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail=str(exc), headers=unauthorized
        ) from exc

    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail="User not found", headers=unauthorized
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return AsyncSessionLocal
