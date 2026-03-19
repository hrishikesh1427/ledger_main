import json

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://ledger:ledger_dev@localhost:5432/ledger"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Encryption
    field_encryption_key: str = ""

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/auth/google/callback"

    # Slack OAuth
    slack_client_id: str = ""
    slack_client_secret: str = ""
    slack_signing_secret: str = ""
    slack_redirect_uri: str = "http://localhost:8000/api/integrations/slack/callback"

    # Gmail (reuses google_client_id and google_client_secret)
    gmail_redirect_uri: str = "http://localhost:8000/api/integrations/gmail/callback"

    # HuggingFace
    huggingface_api_key: str = ""
    huggingface_model_id: str = "mistralai/Mistral-7B-Instruct-v0.3"
    embedding_model_id: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "ledger_documents"
    qdrant_api_key: str = ""
    qdrant_url: str = ""  # For Qdrant Cloud (e.g., https://xxx.aws.cloud.qdrant.io)

    # App
    app_name: str = "Ledger"
    app_env: str = "development"
    cors_origins: str = '["http://localhost:3000"]'

    @property
    def cors_origin_list(self) -> list[str]:
        return json.loads(self.cors_origins)

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
