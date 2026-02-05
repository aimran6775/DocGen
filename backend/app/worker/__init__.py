"""
Celery Worker Configuration

Configures Celery for async task processing.
"""
from celery import Celery
from app.core.config import settings

# Create Celery app
celery_app = Celery(
    "docuflow",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.worker.tasks"],
)

# Configure Celery
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_time_limit=settings.CELERY_TASK_TIME_LIMIT,
    
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_concurrency=settings.CELERY_WORKER_CONCURRENCY,
    
    # Result settings
    result_expires=3600,  # Results expire after 1 hour
    
    # Task routes
    task_routes={
        "app.worker.tasks.generate_documents_task": {"queue": "generation"},
        "app.worker.tasks.cleanup_task": {"queue": "maintenance"},
    },
    
    # Beat schedule for periodic tasks
    beat_schedule={
        "cleanup-old-files": {
            "task": "app.worker.tasks.cleanup_task",
            "schedule": 3600.0,  # Every hour
        },
    },
)
