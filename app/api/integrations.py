import uuid

from fastapi import APIRouter

from app.dependencies import CurrentOrgId, DBSession
from app.integrations.slack.oauth import exchange_slack_code, get_slack_auth_url
from app.integrations.slack.schemas import SlackConfigUpdate
from app.integrations.gmail.oauth import exchange_gmail_code, get_gmail_auth_url
from app.integrations.gmail.schemas import GmailConfigUpdate
from app.schemas.integration import IntegrationAuthURL, IntegrationResponse
from app.services import integration_service

router = APIRouter()


@router.get("", response_model=list[IntegrationResponse])
async def list_integrations(db: DBSession, org_id: CurrentOrgId):
    return await integration_service.list_integrations(db, org_id)


# Slack-specific routes BEFORE the /{integration_id} catch-all
@router.get("/slack/auth", response_model=IntegrationAuthURL)
async def slack_auth(org_id: CurrentOrgId):
    state = str(org_id)
    url = get_slack_auth_url(state)
    return {"url": url, "state": state}


@router.get("/slack/callback", response_model=IntegrationResponse)
async def slack_callback(code: str, state: str, db: DBSession):
    org_id = uuid.UUID(state)
    oauth_response = await exchange_slack_code(code)
    return await integration_service.connect_slack(db, org_id, oauth_response)


# Gmail-specific routes
@router.get("/gmail/auth", response_model=IntegrationAuthURL)
async def gmail_auth(org_id: CurrentOrgId):
    state = str(org_id)
    url = get_gmail_auth_url(state)
    return {"url": url, "state": state}


@router.get("/gmail/callback", response_model=IntegrationResponse)
async def gmail_callback(code: str, state: str, db: DBSession):
    org_id = uuid.UUID(state)
    oauth_response = await exchange_gmail_code(code)
    return await integration_service.connect_gmail(db, org_id, oauth_response)


# Generic integration routes
@router.get("/{integration_id}", response_model=IntegrationResponse)
async def get_integration(integration_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    return await integration_service.get_integration(db, org_id, integration_id)


@router.post("/{integration_id}/disconnect", status_code=204)
async def disconnect(integration_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    await integration_service.disconnect_integration(db, org_id, integration_id)


@router.put("/{integration_id}/config/slack", response_model=IntegrationResponse)
async def update_slack_config(
    integration_id: uuid.UUID,
    data: SlackConfigUpdate,
    db: DBSession,
    org_id: CurrentOrgId,
):
    return await integration_service.update_config(
        db, org_id, integration_id, data.model_dump()
    )


@router.put("/{integration_id}/config/gmail", response_model=IntegrationResponse)
async def update_gmail_config(
    integration_id: uuid.UUID,
    data: GmailConfigUpdate,
    db: DBSession,
    org_id: CurrentOrgId,
):
    return await integration_service.update_config(
        db, org_id, integration_id, data.model_dump()
    )


@router.post("/{integration_id}/sync", status_code=202)
async def trigger_sync(integration_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    await integration_service.trigger_sync(db, org_id, integration_id)
    return {"status": "sync_triggered"}
