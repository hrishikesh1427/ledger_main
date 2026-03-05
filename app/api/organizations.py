from fastapi import APIRouter

from app.dependencies import CurrentOrgId, CurrentUser, DBSession
from app.schemas.organization import InviteMemberRequest, OrgResponse, OrgUpdate
from app.schemas.user import UserResponse
from app.services import org_service

router = APIRouter()


@router.get("", response_model=OrgResponse)
async def get_org(db: DBSession, org_id: CurrentOrgId):
    return await org_service.get_org(db, org_id)


@router.patch("", response_model=OrgResponse)
async def update_org(data: OrgUpdate, db: DBSession, org_id: CurrentOrgId):
    return await org_service.update_org(db, org_id, data)


@router.get("/members", response_model=list[UserResponse])
async def list_members(db: DBSession, org_id: CurrentOrgId):
    return await org_service.list_members(db, org_id)


@router.post("/members", response_model=UserResponse, status_code=201)
async def invite_member(data: InviteMemberRequest, db: DBSession, org_id: CurrentOrgId):
    return await org_service.invite_member(db, org_id, data)
