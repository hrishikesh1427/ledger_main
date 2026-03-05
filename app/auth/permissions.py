from fastapi import Depends, HTTPException, status

from app.dependencies import get_current_user


class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    async def __call__(self, current_user=Depends(get_current_user)):
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user


require_admin = RoleChecker(["admin", "owner"])
require_member = RoleChecker(["admin", "owner", "member"])
