from fastapi import APIRouter

from app.api import auth, organizations, clients, queries, integrations

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(organizations.router, prefix="/org", tags=["organizations"])
api_router.include_router(clients.router, prefix="/clients", tags=["clients"])
api_router.include_router(queries.router, prefix="/query", tags=["queries"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["integrations"])
