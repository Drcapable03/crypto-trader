"""Celery application configuration."""

from celery import Celery
from app.config import settings

celery_app = Celery(
    "cryptex",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["celery_tasks.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30,
    worker_prefetch_multiplier=1,
    broker_connection_retry_on_startup=True,
)

celery_app.conf.beat_schedule = {
    "resolve-expired-trades": {
        "task": "celery_tasks.tasks.resolve_expired_trades",
        "schedule": 30.0,  # Run every 30 seconds
    },
}
