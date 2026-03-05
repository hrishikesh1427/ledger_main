from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "ledger",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "app.worker.tasks.ingestion.*": {"queue": "ingestion"},
        "app.worker.tasks.sync.*": {"queue": "sync"},
    },
    beat_schedule={
        "sync-all-active-integrations": {
            "task": "app.worker.tasks.sync.sync_all_active",
            "schedule": crontab(minute="*/15"),
        },
    },
)

celery_app.autodiscover_tasks(["app.worker.tasks"])
