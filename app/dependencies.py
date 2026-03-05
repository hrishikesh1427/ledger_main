import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_async_session

security = HTTPBearer()

DBSession = Annotated[AsyncSession, Depends(get_async_session)]


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: DBSession,
):
    from app.auth.jwt import decode_token
    from app.models.user import User

    payload = decode_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = await db.get(User, uuid.UUID(payload["sub"]))
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


async def get_current_org_id(
    current_user=Depends(get_current_user),
) -> uuid.UUID:
    return current_user.org_id


# Import User here so type checkers see it, but use a TYPE_CHECKING guard to avoid runtime circular imports
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User

CurrentUser = Annotated["User", Depends(get_current_user)]
CurrentOrgId = Annotated[uuid.UUID, Depends(get_current_org_id)]
