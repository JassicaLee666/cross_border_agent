# app/tasks/celery_app.py
from celery import Celery
from celery.schedules import crontab
from app.config import settings

celery_app = Celery(
    "cross_border_agent",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.scheduled_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_track_started=True,
    beat_schedule={
        # Crawl market data every 6 hours
        "crawl-market-data": {
            "task": "app.tasks.scheduled_tasks.crawl_market_data",
            "schedule": crontab(minute=0, hour="*/6"),
        },
        # Update inventory predictions every hour
        "update-inventory-predictions": {
            "task": "app.tasks.scheduled_tasks.update_inventory_predictions",
            "schedule": crontab(minute=0),
        },
        # Optimize ad bids every 3 hours
        "optimize-ad-bids": {
            "task": "app.tasks.scheduled_tasks.optimize_ad_bids",
            "schedule": crontab(minute=30, hour="*/3"),
        },
        # Process new reviews daily at 8 AM
        "process-new-reviews": {
            "task": "app.tasks.scheduled_tasks.process_new_reviews",
            "schedule": crontab(minute=0, hour=8),
        },
        # Send daily report at 9 AM
        "send-daily-report": {
            "task": "app.tasks.scheduled_tasks.send_daily_report",
            "schedule": crontab(minute=0, hour=9),
        },
    },
)
